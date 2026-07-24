from odoo import fields, models

class ResUsers(models.Model):
    _inherit = "res.users"

    agent_license_code = fields.Char(string="Agent License Code")