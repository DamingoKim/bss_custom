from odoo import models, fields
from odoo.exceptions import ValidationError

class EstatePropertySellWizard(models.TransientModel):
    _name = "estate.property.sell.wizard"
    _description = "Sell Property Wizard"

    property_id = fields.Many2one("estate.property", required=True, readonly=True)

    # 어떤 값이 비었는지 표시(화면에서 field 숨김/표시용)
    need_buyer = fields.Boolean(default=True)
    need_price = fields.Boolean(default=True)

    buyer_id = fields.Many2one("res.partner", string="Buyer")
    selling_price = fields.Float(string="Selling Price")

    def action_confirm_sale(self):
        self.ensure_one()
        prop = self.property_id

        # “비어있어서 물어본 항목”만 강제
        if self.need_buyer and not self.buyer_id:
            raise ValidationError("Buyer is required to sell this property.")
        if self.need_price and not self.selling_price:
            raise ValidationError("Selling Price is required to sell this property.")

        vals = {"state": "sold"}
        if self.buyer_id:
            vals["buyer_id"] = self.buyer_id.id
        if self.selling_price:
            vals["selling_price"] = self.selling_price

        prop.write(vals)
        return {"type": "ir.actions.act_window_close"}