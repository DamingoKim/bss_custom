from odoo import fields, models


class EmployeeAssetType(models.Model):
    _name = "employee.asset.type"
    _description = "Employee Asset Type"
    _order = "name"

    name = fields.Char(string="Asset Type", required=True)
    active = fields.Boolean(default=True)
