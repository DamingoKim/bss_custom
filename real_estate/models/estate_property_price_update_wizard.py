from odoo import models, fields
from odoo.exceptions import ValidationError

class EstatePropertyPriceUpdateWizard(models.TransientModel):
    _name = "estate.property.price.update.wizard"
    _description = "Bulk Update Expected Price Wizard"

    percent = fields.Float(
        string="Increase Percentage (%)",
        required=True,
        help="Example: 10 means +10% (multiply by 1.10).",
    )

    def action_apply(self):
        self.ensure_one()

        if self.percent == 0:
            raise ValidationError("Percentage cannot be 0.")
        # 음수 허용하고 싶으면 아래 Validation 제거
        if self.percent < -100:
            raise ValidationError("Percentage cannot be less than -100%.")

        active_ids = self.env.context.get("active_ids", [])
        if not active_ids:
            raise ValidationError("No properties selected.")

        properties = self.env["estate.property"].browse(active_ids).exists()
        factor = 1.0 + (self.percent / 100.0)

        for p in properties:
            # expected_price가 0이거나 비어 있어도 계산은 가능
            p.expected_price = (p.expected_price or 0.0) * factor

        return {"type": "ir.actions.act_window_close"}