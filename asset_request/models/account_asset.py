from odoo import fields, models


class AccountAsset(models.Model):
    _inherit = "account.asset"

    asset_type_id = fields.Many2one(
        "employee.asset.type",
        string="Asset Type",
    )
    asset_request_id = fields.Many2one(
        "employee.asset.request",
        string="Asset Request",
        readonly=True,
    )
    assigned_employee_id = fields.Many2one(
        "hr.employee",
        string="Assigned Employee",
        readonly=True,
    )
    assignment_date = fields.Datetime(
        string="Assignment Date",
        readonly=True,
    )