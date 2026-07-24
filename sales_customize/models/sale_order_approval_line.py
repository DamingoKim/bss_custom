from odoo import fields, models


class SaleOrderApproverLine(models.Model):
    _name = "sale.order.approver.line"
    _description = "Sale Order Approver Line"
    _order = "sequence asc, id asc"

    order_id = fields.Many2one(
        "sale.order",
        string="Sale Order",
        required=True,
        ondelete="cascade",
    )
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
    state = fields.Selection(
        [
            ("pending", "Pending"),
            ("approved", "Approved"),
            ("refused", "Refused"),
        ],
        string="Status",
        default="pending",
        required=True,
    )
    action_date = fields.Datetime(
        string="Action Date",
    )

    def action_approve(self):
        for line in self:
            line.order_id._action_approve_line(line)

    def action_refuse(self):
        for line in self:
            line.order_id._action_refuse_line(line)