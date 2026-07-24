import base64
import io

import openpyxl

from odoo import fields, models
from odoo.exceptions import ValidationError


class ProductImportWizard(models.TransientModel):
    _name = "product.import.wizard"
    _description = "Product Import Wizard"

    upload_file = fields.Binary(string="Excel File", required=True)
    upload_filename = fields.Char(string="Filename")

    def action_import_products(self):
        self.ensure_one()

        if not self.upload_file:
            raise ValidationError("Please upload an Excel file first.")

        # 1. Decode uploaded file
        file_content = base64.b64decode(self.upload_file)
        file_stream = io.BytesIO(file_content)

        # 2. Load workbook
        try:
            workbook = openpyxl.load_workbook(file_stream)
        except Exception as error:
            raise ValidationError(f"Invalid Excel file. Details: {error}")

        sheet = workbook.active

        # 3. Validate header row
        expected_headers = [
            "Product Code",
            "Product Name",
            "Sales Price",
            "Cost",
            "Category",
            "Product Type",
        ]

        actual_headers = []
        for cell in sheet[1]:
            actual_headers.append(cell.value.strip() if isinstance(cell.value, str) else cell.value)

        if actual_headers != expected_headers:
            raise ValidationError(
                "Invalid Excel template.\n"
                f"Expected headers: {expected_headers}\n"
                f"Found headers: {actual_headers}"
            )

        product_template_model = self.env["product.template"]
        product_category_model = self.env["product.category"]

        created_count = 0
        updated_count = 0
        seen_codes = set()

        # 4. Loop through data rows
        for row_index, row in enumerate(
            sheet.iter_rows(min_row=2, values_only=True),
            start=2,
        ):
            product_code = row[0]
            product_name = row[1]
            sales_price = row[2]
            cost = row[3]
            category_name = row[4]
            product_type = row[5]

            # Skip completely empty rows
            if not any(row):
                continue

            # Normalize values
            product_code = str(product_code).strip() if product_code else ""
            product_name = str(product_name).strip() if product_name else ""
            category_name = str(category_name).strip() if category_name else ""
            product_type = str(product_type).strip() if product_type else ""

            # 5. Validate required fields
            if not product_code:
                raise ValidationError(f"Row {row_index}: Product Code is required.")

            if not product_name:
                raise ValidationError(f"Row {row_index}: Product Name is required.")

            if not category_name:
                raise ValidationError(f"Row {row_index}: Category is required.")

            if not product_type:
                raise ValidationError(f"Row {row_index}: Product Type is required.")

            # 6. Prevent duplicate Product Code inside same file
            if product_code in seen_codes:
                raise ValidationError(
                    f"Row {row_index}: Duplicate Product Code '{product_code}' found in the same file."
                )
            seen_codes.add(product_code)

            # 7. Validate category existence
            category = product_category_model.search([
                ("name", "=", category_name)
            ], limit=1)

            if not category:
                raise ValidationError(
                    f"Row {row_index}: Category '{category_name}' does not exist."
                )

            # 8. Normalize product type
            product_type_map = {
                "consu": "consu",
                "goods" : "goods",
                "service": "service",
                "combo": "combo",
            }

            normalized_type = product_type_map.get(product_type.lower())
            if not normalized_type:
                raise ValidationError(
                    f"Row {row_index}: Invalid Product Type '{product_type}'. "
                    "Allowed values: Goods, Service, Combo"
                )

            # 9. Prepare values
            vals = {
                "default_code": product_code,
                "name": product_name,
                "list_price": float(sales_price or 0.0),
                "standard_price": float(cost or 0.0),
                "categ_id": category.id,
                "type": normalized_type,
            }

            # 10. Search existing product by Product Code
            existing_product = product_template_model.search([
                ("default_code", "=", product_code)
            ], limit=1)

            if existing_product:
                existing_product.write(vals)
                updated_count += 1
            else:
                product_template_model.create(vals)
                created_count += 1

        # 11. Success notification
        message = (
            f"Product import completed successfully.\n"
            f"Created: {created_count}\n"
            f"Updated: {updated_count}"
        )

        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": "Import Completed",
                "message": message,
                "type": "success",
                "sticky": False,
            },
        }