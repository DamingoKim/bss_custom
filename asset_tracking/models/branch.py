from odoo import models, fields


class Branch(models.Model):
    _inherit = "asset.tracking.branch"

    current_asset_ids = fields.One2many(
        "asset.tracking.asset",
        "current_branch_id",
        string="Current Assets",
    )