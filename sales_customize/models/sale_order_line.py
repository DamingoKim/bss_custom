from odoo import api, fields, models


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    discount_amount = fields.Monetary(
        string="Discount Amount",
        compute="_compute_discount_amount",
        store=True,
        currency_field="currency_id",
    )

    @api.depends("product_uom_qty", "price_unit", "discount")
    def _compute_discount_amount(self):
        for line in self:
            original_amount = line.price_unit * line.product_uom_qty
            line.discount_amount = original_amount * (line.discount / 100.0)