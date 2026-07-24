from odoo import api, fields, models
from odoo.exceptions import ValidationError


class ApprovalConfiguration(models.Model):
    _name = "approval.configuration"
    _description = "Approval Configuration"
    _order = "amount_from asc"

    amount_from = fields.Float(
        string="Amount From",
        required=True,
    )
    amount_to = fields.Float(
        string="Amount To",
        required=True,
    )
    approval_role = fields.Selection(
        [
            ("manager", "Manager"),
            ("director", "Director"),
        ],
        string="Approval Role",
        required=True,
    )
    active = fields.Boolean(
        string="Active",
        default=True,
    )

    @api.constrains("amount_from", "amount_to")
    def _check_amount_range(self):
        for rec in self:
            if rec.amount_from >= rec.amount_to:
                raise ValidationError("Amount From must be less than Amount To.")

    @api.constrains("amount_from", "amount_to", "active")
    def _check_overlapping_ranges(self):
        for rec in self:
            if not rec.active:
                continue

            overlapping_records = self.search([
                ("id", "!=", rec.id),
                ("active", "=", True),
                ("amount_from", "<=", rec.amount_to),
                ("amount_to", ">=", rec.amount_from),
            ], limit=1)

            if overlapping_records:
                raise ValidationError(
                    "Overlapping approval ranges are not allowed."
                )