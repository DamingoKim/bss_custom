from odoo import models, fields, api
from odoo.exceptions import UserError
from markupsafe import Markup


class AssetTransferWizard(models.TransientModel):
    _name = "asset.transfer.wizard"
    _description = "Asset Transfer Wizard"

    asset_id = fields.Many2one(
        comodel_name="account.asset",
        string="Asset",
        required=True,
        readonly=True,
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
    )

    transfer_date = fields.Date(
        string="Transfer Date",
        required=True,
        default=fields.Date.context_today,
    )

    interbranch_transfer_account_id = fields.Many2one(
        comodel_name="account.account",
        string="Interbranch Transfer Account",
        required=True,
    )

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)

        asset = self.env["account.asset"].browse(
            self.env.context.get("default_asset_id")
        )

        if asset:
            res["asset_id"] = asset.id

            if asset.current_branch_id:
                res["from_branch_id"] = asset.current_branch_id.id

        return res

    def _check_transfer_requirements(self):
        self.ensure_one()

        asset = self.asset_id

        if not asset:
            raise UserError("No asset selected for transfer.")

        if not self.to_branch_id:
            raise UserError("Please select the destination branch.")

        if not self.transfer_date:
            raise UserError("Please select the transfer date.")

        if not self.interbranch_transfer_account_id:
            raise UserError("Please select the interbranch transfer account.")
        
        if self.from_branch_id and self.from_branch_id == self.to_branch_id:
            raise UserError("Source branch and destination branch cannot be the same.")

        if asset.value_residual <= 0:
            raise UserError("Only assets with remaining residual value can be transferred.")

        unposted_depreciation_moves = asset.depreciation_move_ids.filtered(
            lambda move: move.date <= self.transfer_date and move.state != "posted"
        )

        if unposted_depreciation_moves:
            raise UserError(
                "Please post all depreciation entries up to the transfer date first."
            )

    def action_confirm_transfer(self):
        self.ensure_one()

        self._check_transfer_requirements()

        transfer_values = self._prepare_transfer_values()

        source_move = self._create_source_branch_closing_move(transfer_values)

        new_asset = self._create_destination_asset(transfer_values)

        destination_move = self._create_destination_branch_asset_move(
            new_asset,
            transfer_values,
        )

        self.asset_id.write({
            "state": "close",
            "transferred_asset_id": new_asset.id,
        })

        self.asset_id.message_post(
            body=Markup("""
                <div>
                    <p><strong>Asset Transfer Completed</strong></p>
                    <table class="table table-sm o_main_table">
                        <tbody>
                            <tr>
                                <td><strong>From Branch</strong></td>
                                <td>{from_branch}</td>
                            </tr>
                            <tr>
                                <td><strong>To Branch</strong></td>
                                <td>{to_branch}</td>
                            </tr>
                            <tr>
                                <td><strong>Transfer Date</strong></td>
                                <td>{transfer_date}</td>
                            </tr>
                            <tr>
                                <td><strong>Source Journal Entry</strong></td>
                                <td>{source_move}</td>
                            </tr>
                            <tr>
                                <td><strong>Destination Journal Entry</strong></td>
                                <td>{destination_move}</td>
                            </tr>
                            <tr>
                                <td><strong>New Transferred Asset</strong></td>
                                <td>{new_asset}</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            """).format(
                from_branch=self.from_branch_id.display_name if self.from_branch_id else "No Branch",
                to_branch=self.to_branch_id.display_name,
                transfer_date=self.transfer_date,
                source_move=source_move.name,
                destination_move=destination_move.name,
                new_asset=new_asset.display_name,
            )
        )

        return {
            "type": "ir.actions.act_window_close",
        }

    def _prepare_transfer_values(self):
        self.ensure_one()

        asset = self.asset_id

        gross_value = asset.original_value
        residual_value = asset.value_residual
        depreciated_value = gross_value - residual_value

        posted_depreciation_moves = asset.depreciation_move_ids.filtered(
            lambda move: move.state == "posted"
        )

        months_already_depreciated = len(posted_depreciation_moves)
        months_left = asset.method_number - months_already_depreciated

        if months_left <= 0:
            raise UserError("There is no remaining depreciation period for this asset.")

        return {
            "gross_value": gross_value,
            "residual_value": residual_value,
            "depreciated_value": depreciated_value,
            "months_already_depreciated": months_already_depreciated,
            "months_left": months_left,
        }
    
    def _create_source_branch_closing_move(self, transfer_values):
        self.ensure_one()

        asset = self.asset_id

        move = self.env["account.move"].create({
            "date": self.transfer_date,
            "ref": f"Asset Transfer Out - {asset.name}",
            "journal_id": asset.journal_id.id,
            "line_ids": [
                (0, 0, {
                    "name": f"Close Asset - {asset.name}",
                    "account_id": asset.account_asset_id.id,
                    "debit": 0.0,
                    "credit": transfer_values["gross_value"],
                }),
                (0, 0, {
                    "name": f"Accumulated Depreciation - {asset.name}",
                    "account_id": asset.account_depreciation_id.id,
                    "debit": transfer_values["depreciated_value"],
                    "credit": 0.0,
                }),
                (0, 0, {
                    "name": f"Interbranch Transfer - {asset.name}",
                    "account_id": self.interbranch_transfer_account_id.id,
                    "debit": transfer_values["residual_value"],
                    "credit": 0.0,
                }),
            ],
        })

        move.action_post()

        return move
    
    def _create_destination_branch_asset_move(self, new_asset, transfer_values):
        self.ensure_one()

        move = self.env["account.move"].create({
            "date": self.transfer_date,
            "ref": f"Asset Transfer In - {new_asset.name}",
            "journal_id": new_asset.journal_id.id,
            "line_ids": [
                (0, 0, {
                    "name": f"New Asset - {new_asset.name}",
                    "account_id": new_asset.account_asset_id.id,
                    "debit": transfer_values["residual_value"],
                    "credit": 0.0,
                    "analytic_distribution": {
                        str(self.to_branch_id.id): 100.0
                    },
                }),
                (0, 0, {
                    "name": f"Interbranch Transfer - {new_asset.name}",
                    "account_id": self.interbranch_transfer_account_id.id,
                    "debit": 0.0,
                    "credit": transfer_values["residual_value"],
                    "analytic_distribution": {
                        str(self.to_branch_id.id): 100.0
                    },
                }),
            ],
        })

        move.action_post()
        return move
        
    def _create_transfer_record(self, transfer_values, source_move, destination_move):
        self.ensure_one()

        return self.env["asset.transfer.record"].create({
            "asset_id": self.asset_id.id,
            "from_branch_id": self.from_branch_id.id if self.from_branch_id else False,
            "to_branch_id": self.to_branch_id.id,
            "transfer_date": self.transfer_date,
            "interbranch_transfer_account_id": self.interbranch_transfer_account_id.id,
            "source_move_id": source_move.id,
            "destination_move_id": destination_move.id,
            "gross_value": transfer_values["gross_value"],
            "residual_value": transfer_values["residual_value"],
            "depreciated_value": transfer_values["depreciated_value"],
            "months_already_depreciated": transfer_values["months_already_depreciated"],
            "months_left": transfer_values["months_left"],
        })
    
    def _create_destination_asset(self, transfer_values):
        self.ensure_one()

        source_asset = self.asset_id

        new_asset = source_asset.copy({
            "name": f"{source_asset.name} - Transferred",
            "original_value": transfer_values["residual_value"],
            "acquisition_date": self.transfer_date,
            "method_number": transfer_values["months_left"],
            "current_branch_id": self.to_branch_id.id,
            "source_asset_id": source_asset.id,
            "transferred_asset_id": False,
        })

        return new_asset