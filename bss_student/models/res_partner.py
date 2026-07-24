from odoo import fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    is_student = fields.Boolean(string="Is Student")
    student_id = fields.Many2one(
        "bss.student",
        string="Student",
        ondelete="set null",
    )

    partner_id = fields.Many2one(
        'res.partner',
        string='Contact'
    )

    user_id = fields.Many2one(
        'res.users',
        string='User'
    )