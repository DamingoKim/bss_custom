from markupsafe import Markup
from odoo import models, fields


class ProductProduct(models.Model):
    _inherit = "product.product"

    minimum_stock_qty = fields.Float(
        string="Minimum Stock Quantity",
        default=5.0,
    )

    def _cron_check_low_stock_products(self):
        products = self.search([
            ("minimum_stock_qty", ">", 0),
            ("active", "=", True),
        ])

        low_stock_products = products.filtered(
            lambda product: product.qty_available < product.minimum_stock_qty
        )

        for product in low_stock_products:
            product._send_low_stock_alert()

    def _send_low_stock_alert(self):
        self.ensure_one()

        user = self.env.ref("base.user_admin", raise_if_not_found=False)
        if not user:
            return


        activity_type = self.env.ref("mail.mail_activity_data_todo")

        message = Markup(
            f"Stocks need replenishment!"
            f"Low Stock Alert: {self.display_name}<br/>"
            f"Quantity On Hand: {self.qty_available}<br/>"
            f"Minimum Stock Quantity: {self.minimum_stock_qty}"
        )

        existing_activity = self.env["mail.activity"].search([
            ("res_model", "=", "product.template"),
            ("res_id", "=", self.product_tmpl_id.id),
            ("activity_type_id", "=", activity_type.id),
            ("user_id", "=", user.id),
            ("summary", "=", "Inventory Low Stock Alert"),
        ], limit=1)

        if existing_activity:
            return

        self.product_tmpl_id.activity_schedule(
            "mail.mail_activity_data_todo",
            user_id=user.id,
            summary="Inventory Low Stock Alert",
            note=message,
        )