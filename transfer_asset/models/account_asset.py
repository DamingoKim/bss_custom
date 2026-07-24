from odoo import models, fields


class AccountAsset(models.Model):
    _inherit = "account.asset"

    current_branch_id = fields.Many2one(
        comodel_name="account.analytic.account",
        string="Current Branch",
        copy=False,
        readonly=True,
    )

    source_asset_id = fields.Many2one(
        comodel_name="account.asset",
        string="Source Asset",
        copy=False,
        readonly=True,
    )

    transferred_asset_id = fields.Many2one(
        comodel_name="account.asset",
        string="Transferred Asset",
        copy=False,
        readonly=True,
    )

    def action_open_asset_transfer_wizard(self):
        self.ensure_one()

        return {
            "type": "ir.actions.act_window",
            "name": "Transfer Asset",
            "res_model": "asset.transfer.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_asset_id": self.id,
            },
        }

    def action_open_transferred_asset(self):
        self.ensure_one()

        if not self.transferred_asset_id:
            return False

        return {
            "type": "ir.actions.act_window",
            "name": "Transferred Asset",
            "res_model": "account.asset",
            "view_mode": "form",
            "res_id": self.transferred_asset_id.id,
            "target": "current",
        }