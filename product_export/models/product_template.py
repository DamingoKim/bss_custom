import base64
import io

import xlsxwriter

from odoo import models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    def action_open_product_import_wizard(self):
        return {
            "type": "ir.actions.act_window",
            "name": "Import Product Update",
            "res_model": "product.import.wizard",
            "view_mode": "form",
            "target": "new",
        }

    def action_export_product_template(self):
        """
        Export the current product record into an Excel file.
        One product form record -> one Excel row.
        """
        self.ensure_one()

        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {"in_memory": True})
        worksheet = workbook.add_worksheet("Product")

        header_format = workbook.add_format({
            "bold": True,
            "bg_color": "#D9EAF7",
            "border": 1,
        })
        cell_format = workbook.add_format({
            "border": 1,
        })

        headers = [
            "Product Code",
            "Product Name",
            "Sales Price",
            "Cost",
            "Category",
            "Product Type",
        ]

        # Header row
        for col, header in enumerate(headers):
            worksheet.write(0, col, header, header_format)

        # Current record values
        row_data = [
            self.default_code or "",
            self.name or "",
            self.list_price or 0.0,
            self.standard_price or 0.0,
            self.categ_id.name or "",
            self.type or "",
        ]

        for col, value in enumerate(row_data):
            worksheet.write(1, col, value, cell_format)

        worksheet.set_column(0, 0, 18)
        worksheet.set_column(1, 1, 30)
        worksheet.set_column(2, 3, 15)
        worksheet.set_column(4, 4, 20)
        worksheet.set_column(5, 5, 18)

        workbook.close()
        output.seek(0)

        file_data = output.getvalue()
        filename = f"{(self.default_code or self.name or 'product').replace('/', '_')}_export.xlsx"

        attachment = self.env["ir.attachment"].create({
            "name": filename,
            "type": "binary",
            "datas": base64.b64encode(file_data),
            "mimetype": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "res_model": "product.template",
            "res_id": self.id,
        })

        return {
            "type": "ir.actions.act_url",
            "url": f"/web/content/{attachment.id}?download=true",
            "target": "self",
        }