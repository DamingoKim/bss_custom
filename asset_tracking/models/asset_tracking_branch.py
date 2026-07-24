from odoo import fields, models, api


class AssetTrackingBranch(models.Model):
    _name = "asset.tracking.branch"
    _description = "Asset Tracking Branch"

    name = fields.Char(string="Branch Name", required=True)
    code = fields.Char(string="Branch Code")
    address = fields.Text(string="Address")
    active = fields.Boolean(string="Active", default=True)
    asset_count = fields.Integer(
        string="Assets Count",
        compute="_compute_asset_count",
    )

    current_asset_count = fields.Integer(
        string="Total Assets",
        compute="_compute_current_asset_count",
    )

    @api.depends('name')
    def _compute_current_asset_count(self):
        for record in self:
            record.current_asset_count = self.env["asset.tracking.asset"].search_count([
                ("current_branch_id", "=", record.id)
                ])