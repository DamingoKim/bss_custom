from odoo import models


class ProductProduct(models.Model):
    _inherit = "product.product"

    def action_export_product_template(self):
        return self.product_tmpl_id.action_export_product_template()

    def action_open_product_import_wizard(self):
        return self.product_tmpl_id.action_open_product_import_wizard()