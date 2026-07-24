from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError
from markupsafe import Markup


class EmployeeAssetRequest(models.Model):
    _name = "employee.asset.request"
    _description = "Employee Asset Request"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "id desc"

    name = fields.Char(
        string="Request ID",
        required=True,
        copy=False,
        readonly=True,
        default="New",
    )
    employee_id = fields.Many2one(
        "hr.employee",
        string="Employee",
        required=True,
        default=lambda self: self._default_employee_id(),
    )
    department_id = fields.Many2one(
        "hr.department",
        string="Department",
        related="employee_id.department_id",
        store=True,
        readonly=True,
    )
    manager_id = fields.Many2one(
        "hr.employee",
        string="Manager",
        related="employee_id.parent_id",
        store=True,
        readonly=True,
    )
    request_date = fields.Datetime(
        string="Request Date",
        default=fields.Datetime.now,
        readonly=True,
    )
    asset_type_id = fields.Many2one(
        "employee.asset.type",
        string="Asset Type",
        required=True,
    )
    quantity = fields.Integer(
        string="Quantity",
        default=1,
        required=True,
    )
    reason = fields.Text(string="Reason")

    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("submitted", "Submitted"),
            ("assigned", "Assigned"),
            ("cancelled", "Cancelled"),
        ],
        string="Status",
        default="draft",
    )

    approval_status = fields.Selection(
        [
            ("pending", "Pending"),
            ("approved", "Approved"),
            ("rejected", "Rejected"),
        ],
        string="Approval Status",
        default="pending",
    )

    is_current_manager = fields.Boolean(
        string="Is Current Manager",
        compute="_compute_is_current_manager",
    )

    assignment_date = fields.Datetime(
        string="Assignment Date",
        readonly=True,
    )

    assigned_asset_ids = fields.Many2many(
        "account.asset",
        "employee_asset_request_account_asset_rel",
        "request_id",
        "asset_id",
        string="Assigned Assets",
        readonly=True,
    )

    @api.model
    def _default_employee_id(self):
        employee = self.env["hr.employee"].search(
            [("user_id", "=", self.env.user.id)],
            limit=1,
        )
        return employee.id

    @api.depends("manager_id")
    def _compute_is_current_manager(self):
        current_employee = self.env["hr.employee"].search(
            [("user_id", "=", self.env.user.id)],
            limit=1,
        )
        for rec in self:
            rec.is_current_manager = bool(
                current_employee
                and rec.manager_id
                and current_employee.id == rec.manager_id.id
            )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get("name") or vals.get("name") == "New":
                vals["name"] = (
                    self.env["ir.sequence"].next_by_code("employee.asset.request")
                    or "New"
                )
        return super().create(vals_list)

    @api.constrains("quantity")
    def _check_quantity(self):
        for rec in self:
            if rec.quantity <= 0:
                raise ValidationError("Quantity must be greater than 0.")

    def _post_request_note(self, body):
        self.ensure_one()
        if not body:
            return
        self.message_post(
            body=body,
            subtype_xmlid="mail.mt_note",
        )

    def _check_group_employee(self):
        if not self.env.user.has_group("asset_request.group_asset_request_employee"):
            raise UserError("Only asset request employees can perform this action.")

    def _check_group_manager(self):
        if not self.env.user.has_group("asset_request.group_asset_request_manager"):
            raise UserError("Only asset request managers can perform this action.")

    def _check_actual_manager(self):
        self.ensure_one()
        if not self.is_current_manager:
            raise UserError("Only the assigned manager can perform this action.")

    def _check_owner(self):
        self.ensure_one()
        if self.employee_id.user_id != self.env.user:
            raise UserError("You can only perform this action on your own request.")

    def _check_owner_or_manager(self):
        self.ensure_one()
        is_owner = self.employee_id.user_id == self.env.user
        is_manager = self.env.user.has_group(
            "asset_request.group_asset_request_manager"
        )
        if not (is_owner or is_manager):
            raise UserError(
                "You can only manage your own request unless you are a manager."
            )

    def action_submit(self):
        for rec in self:
            rec._check_group_employee()
            rec._check_owner()

            if rec.state != "draft":
                raise UserError("Only draft requests can be submitted.")

            rec.state = "submitted"
            rec.approval_status = "pending"

            rec._create_manager_approval_email()
            rec._notify_manager()

            rec.message_post(
                subject=f"Asset Request {rec.name}",
                body=Markup(f"""
                    <p>Dear {rec.manager_id.name or '-'},</p>

                    <p>{rec.employee_id.name or '-'} has submitted an asset request.</p>

                    <p><strong>Details:</strong></p>
                    <ul>
                        <li><strong>Asset:</strong> {rec.asset_type_id.name or '-'}</li>
                        <li><strong>Quantity:</strong> {rec.quantity or 0}</li>
                        <li><strong>Reason:</strong> {rec.reason or '-'}</li>
                    </ul>

                    <p>Please review this request.</p>
                """),
                subtype_xmlid="mail.mt_note",
            )

    def action_approve(self):
        for rec in self:
            rec._check_group_manager()
            rec._check_actual_manager()

            if rec.state != "submitted":
                raise UserError("Only submitted requests can be approved.")

            if rec.approval_status != "pending":
                raise UserError("Only pending requests can be approved.")

            rec.approval_status = "approved"
            rec._post_request_note("Request approved.")

    def action_reject(self):
        for rec in self:
            rec._check_group_manager()
            rec._check_actual_manager()

            if rec.state != "submitted":
                raise UserError("Only submitted requests can be rejected.")

            if rec.approval_status != "pending":
                raise UserError("Only pending requests can be rejected.")

            rec.approval_status = "rejected"
            rec._post_request_note("Request rejected.")

    def action_cancel(self):
        for rec in self:
            rec._check_owner_or_manager()

            if rec.state == "assigned":
                raise UserError("Assigned requests cannot be cancelled.")

            rec.state = "cancelled"

    def action_reset_to_draft(self):
        for rec in self:
            rec._check_group_manager()

            if rec.state == "assigned":
                raise UserError("Assigned requests cannot be reset to draft.")

            rec.state = "draft"
            rec.approval_status = "pending"

    def action_assign(self):
        self.ensure_one()

        self._check_group_manager()
        self._check_actual_manager()

        if self.state != "submitted":
            raise UserError("Only submitted requests can be assigned.")

        if self.approval_status != "approved":
            raise UserError("Only approved requests can be assigned.")

        return {
            "type": "ir.actions.act_window",
            "name": "Assign Assets",
            "res_model": "asset.assignment.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_request_id": self.id,
            },
        }

    def unlink(self):
        for rec in self:
            if rec.state != "draft":
                raise UserError("Only draft requests can be deleted.")

            is_owner = rec.employee_id.user_id == self.env.user
            is_manager = self.env.user.has_group(
                "asset_request.group_asset_request_manager"
            )

            if not (is_owner or is_manager):
                raise UserError(
                    "You can only delete your own draft request unless you are a manager."
                )

        return super().unlink()

    def _create_manager_approval_email(self):
        for rec in self:
            if not rec.manager_id or not rec.manager_id.user_id:
                raise UserError("Manager user is not linked.")

            manager_partner = rec.manager_id.user_id.partner_id
            if not manager_partner.email:
                raise UserError("Manager partner email is missing.")

            employee_partner = (
                rec.employee_id.user_id.partner_id
                if rec.employee_id.user_id
                else False
            )
            email_from = (
                employee_partner.email
                if employee_partner and employee_partner.email
                else self.env.user.email or False
            )

            base_url = self.env["ir.config_parameter"].sudo().get_param("web.base.url")
            url = (
                f"{base_url}/web#id={rec.id}"
                f"&model=employee.asset.request"
                f"&view_type=form"
            )

            body_html = Markup(f"""
                <div>
                    <hr/>
                    <p>
                        <a href="{url}"
                           style="
                               display:inline-block;
                               padding:10px 16px;
                               background-color:#875A7B;
                               color:white;
                               text-decoration:none;
                               border-radius:4px;
                           ">
                            View Employee Asset Request
                        </a>
                    </p>

                    <p><strong>Activity:</strong> Asset Request Approval</p>
                    <p><strong>Deadline:</strong> {fields.Date.today()}</p>
                    <hr/>

                    <p>Dear {rec.manager_id.name or 'Manager'},</p>

                    <p>{rec.employee_id.name or 'Employee'} has assigned you the following activity.</p>

                    <p><strong>Request Details</strong></p>
                    <ul>
                        <li><strong>Request ID:</strong> {rec.name or '-'}</li>
                        <li><strong>Employee:</strong> {rec.employee_id.name or '-'}</li>
                        <li><strong>Department:</strong> {rec.department_id.name or '-'}</li>
                        <li><strong>Asset Type:</strong> {rec.asset_type_id.name or '-'}</li>
                        <li><strong>Quantity:</strong> {rec.quantity or 0}</li>
                        <li><strong>Reason:</strong> {rec.reason or '-'}</li>
                    </ul>

                    <p>Please review and approve or reject this request.</p>
                </div>
            """)

            mail_values = {
                "subject": f'"{rec.name}: Approve Asset Request" assigned to you',
                "email_to": manager_partner.email,
                "recipient_ids": [(4, manager_partner.id)],
                "email_from": email_from,
                "body_html": body_html,
                # "model": "employee.asset.request",
                # "res_id": rec.id,
            }

            mail = self.env["mail.mail"].create(mail_values)
            mail.send()

    def _notify_manager(self):
        for rec in self:
            if not rec.manager_id or not rec.manager_id.user_id:
                continue

            activity_type = self.env.ref("mail.mail_activity_data_todo")

            rec.activity_schedule(
                activity_type_id=activity_type.id,
                user_id=rec.manager_id.user_id.id,
                summary=f"Approve Request {rec.name}",
                note=f"""
                    {rec.employee_id.name} submitted an asset request.

                    Asset: {rec.asset_type_id.name or '-'}
                    Quantity: {rec.quantity or 0}
                """,
            )