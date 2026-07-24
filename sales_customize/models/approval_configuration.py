from odoo import api, fields, models
from odoo.exceptions import ValidationError


class SalesApprovalConfiguration(models.Model):
    _name = "sales.approval.configuration"
    _description = "Sales Approval Configuration"
    _order = "sequence asc, id asc"

    approver_id = fields.Many2one(
        "res.users",
        string="Approver",
        required=True,
    )
    sequence = fields.Integer(
        string="Sequence",
        required=True,
        default=1,
    )
    active = fields.Boolean(
        string="Active",
        default=True,
    )

    _sql_constraints = [
        (
            "unique_sales_approval_approver_sequence",
            "unique(approver_id, sequence)",
            "This approver and sequence combination must be unique.",
        ),
    ]

    @api.constrains("sequence")
    def _check_sequence(self):
        for record in self:
            if record.sequence < 1:
                raise ValidationError("Sequence must be greater than 0.")