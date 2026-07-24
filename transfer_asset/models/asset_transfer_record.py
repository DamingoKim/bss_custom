from odoo import models, fields


class AssetTransferRecord(models.Model):
    _name = "asset.transfer.record"
    _description = "Asset Transfer Record"
    _order = "transfer_date desc, id desc"

    asset_id = fields.Many2one(
        comodel_name="account.asset",
        string="Asset",
        required=True,
        readonly=True,
        ondelete="cascade",
    )

    from_branch_id = fields.Many2one(
        comodel_name="account.analytic.account",
        string="From Branch",
        readonly=True,
    )

    to_branch_id = fields.Many2one(
        comodel_name="account.analytic.account",
        string="To Branch",
        required=True,
        readonly=True,
    )

    transfer_date = fields.Date(
        string="Transfer Date",
        required=True,
        readonly=True,
    )

    interbranch_transfer_account_id = fields.Many2one(
        comodel_name="account.account",
        string="Interbranch Transfer Account",
        required=True,
        readonly=True,
    )

    source_move_id = fields.Many2one(
        comodel_name="account.move",
        string="Source Closing Journal Entry",
        readonly=True,
    )

    destination_move_id = fields.Many2one(
        comodel_name="account.move",
        string="Destination Journal Entry",
        readonly=True,
    )

    gross_value = fields.Monetary(
        string="Gross Value",
        readonly=True,
    )

    residual_value = fields.Monetary(
        string="Residual Value",
        readonly=True,
    )

    depreciated_value = fields.Monetary(
        string="Depreciated Value",
        readonly=True,
    )

    months_already_depreciated = fields.Integer(
        string="Months Already Depreciated",
        readonly=True,
    )

    months_left = fields.Integer(
        string="Months Left",
        readonly=True,
    )

    company_id = fields.Many2one(
        related="asset_id.company_id",
        store=True,
        readonly=True,
    )

    currency_id = fields.Many2one(
        related="company_id.currency_id",
        store=True,
        readonly=True,
    )