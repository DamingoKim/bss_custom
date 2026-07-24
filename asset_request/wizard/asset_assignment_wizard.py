from odoo import fields, models
from odoo.exceptions import UserError, ValidationError


class AssetAssignmentWizard(models.TransientModel):
    _name = "asset.assignment.wizard"
    _description = "Asset Assignment Wizard"

    request_id = fields.Many2one(
        "employee.asset.request",
        string="Request",
        required=True,
        readonly=True,
    )
    employee_id = fields.Many2one(
        "hr.employee",
        related="request_id.employee_id",
        string="Employee",
        readonly=True,
    )
    requested_quantity = fields.Integer(
        related="request_id.quantity",
        string="Requested Quantity",
        readonly=True,
    )
    available_asset_ids = fields.Many2many(
        "account.asset",
        compute="_compute_available_asset_ids",
        string="Available Assets",
    )
    asset_ids = fields.Many2many(
        "account.asset",
        string="Assets",
        domain="[('id', 'in', available_asset_ids)]",
    )
    request_asset_type_id = fields.Many2one(
        "employee.asset.type",
        related="request_id.asset_type_id",
        string="Asset Type",
        readonly=True,
    )

    def _compute_available_asset_ids(self):
        for wizard in self:
            if wizard.request_id.asset_type_id:
                assets = self.env["account.asset"].search([
                    ("asset_request_id", "=", False),
                    ("asset_type_id", "=", wizard.request_id.asset_type_id.id),
                ])
            else:
                assets = self.env["account.asset"].browse([])
            wizard.available_asset_ids = assets

    def action_confirm_assignment(self):
        self.ensure_one()
        request = self.request_id

        if request.state != "submitted":
            raise UserError("Only submitted requests can be assigned.")

        if request.approval_status != "approved":
            raise UserError("Only approved requests can be assigned.")

        if not request.is_current_manager:
            raise UserError("Only the manager can assign this request.")

        if len(self.asset_ids) != request.quantity:
            raise ValidationError("Selected assets must exactly match requested quantity.")

        now = fields.Datetime.now()

        self.asset_ids.write({
            "asset_request_id": request.id,
            "assigned_employee_id": request.employee_id.id,
            "assignment_date": now,
        })

        request.write({
            "state": "assigned",
            "assignment_date": now,
            "assigned_asset_ids": [(6, 0, self.asset_ids.ids)],
        })

        request.message_post(body="Assets have been assigned successfully.")

        return {"type": "ir.actions.act_window_close"}