from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError


class AssetTrackingTransfer(models.Model):
    _name = "asset.tracking.transfer"
    _description = "Asset Tracking Transfer"

    name = fields.Char(
        string="Transfer Reference",
        required=True,
        default="New",
        readonly=True,
        copy=False,
    )

    asset_id = fields.Many2one(
        "asset.tracking.asset",
        string="Asset",
        required=True,
    )

    from_branch_id = fields.Many2one(
        "asset.tracking.branch",
        string="From Branch",
        required=True,
    )

    to_branch_id = fields.Many2one(
        "asset.tracking.branch",
        string="To Branch",
        required=True,
    )

    transfer_date = fields.Date(
        string="Transfer Date",
        default=fields.Date.context_today,
    )

    requested_by_id = fields.Many2one(
        "res.users",
        string="Requested By",
        default=lambda self: self.env.user,
        readonly=True,
    )

    note = fields.Text(string="Note")

    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("submitted", "Submitted"),
            ("done", "Done"),
            ("cancelled", "Cancelled"),
        ],
        string="Status",
        default="draft",
        required=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", "New") == "New":
                vals["name"] = self.env["ir.sequence"].next_by_code(
                    "asset.tracking.transfer"
                ) or "New"

        return super().create(vals_list)

    @api.onchange("asset_id")
    def _onchange_asset_id(self):
        for record in self:
            if record.asset_id:
                record.from_branch_id = record.asset_id.current_branch_id

    @api.constrains("from_branch_id", "to_branch_id")
    def _check_different_branches(self):
        for record in self:
            if (
                record.from_branch_id
                and record.to_branch_id
                and record.from_branch_id == record.to_branch_id
            ):
                raise ValidationError(
                    "From Branch and To Branch cannot be the same."
                )

    @api.constrains("asset_id", "from_branch_id")
    def _check_from_branch_matches_asset_current_branch(self):
        for record in self:
            if (
                record.asset_id
                and record.from_branch_id
                and record.asset_id.current_branch_id
                and record.from_branch_id != record.asset_id.current_branch_id
                and record.state != "done"
            ):
                raise ValidationError(
                    "From Branch must match the asset's current branch."
                )

    def action_submit(self):
        for record in self:
            if record.state != "draft":
                raise UserError("Only draft transfers can be submitted.")

            if record.from_branch_id != record.asset_id.current_branch_id:
                raise UserError(
                    "From Branch must match the asset's current branch before submitting."
                )

            if record.from_branch_id == record.to_branch_id:
                raise UserError(
                    "From Branch and To Branch cannot be the same."
                )

            record.state = "submitted"

    def action_done(self):
        for record in self:
            if record.state != "submitted":
                raise UserError("Only submitted transfers can be marked as done.")

            if record.from_branch_id != record.asset_id.current_branch_id:
                raise UserError(
                    "This asset is no longer in the selected From Branch."
                )

            if record.from_branch_id == record.to_branch_id:
                raise UserError(
                    "From Branch and To Branch cannot be the same."
                )

            record.asset_id.current_branch_id = record.to_branch_id
            record.state = "done"

    def action_cancel(self):
        for record in self:
            if record.state == "done":
                raise UserError("Done transfers cannot be cancelled.")

            record.state = "cancelled"

    def action_reset_to_draft(self):
        for record in self:
            if record.state != "cancelled":
                raise UserError("Only cancelled transfers can be reset to draft.")

            record.state = "draft"