from odoo import fields, models


class AssetTrackingAsset(models.Model):
    _name = "asset.tracking.asset"
    _description = "Asset Tracking Asset"

    name = fields.Char(string="Asset Name", required=True)
    code = fields.Char(string="Asset Code", required=True)
    current_branch_id = fields.Many2one(
        "asset.tracking.branch",
        string="Current Branch",
        required=True,
    )
    responsible_user_id = fields.Many2one(
        "res.users",
        string="Responsible User",
    )
    description = fields.Text(string="Description")
    active = fields.Boolean(string="Active", default=True)