from markupsafe import Markup

from datetime import timedelta
from odoo import api, fields, models
from odoo.exceptions import UserError


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    approval_state = fields.Selection(
        [
            ("draft", "Draft"),
            ("to_approve", "To Approve"),
            ("approved", "Approved"),
            ("rejected", "Rejected"),
        ],
        string="Approval State",
        default="draft",
        copy=False,
    )

    approval_role_required = fields.Selection(
        [
            ("manager", "Manager"),
            ("director", "Director"),
        ],
        string="Required Approval Role",
        copy=False,
        readonly=True,
    )

    requester_id = fields.Many2one(
        "res.users",
        string="Requester",
        copy=False,
        readonly=True,
    )

    requested_datetime = fields.Datetime(
        string="Requested Datetime",
        copy=False,
        readonly=True,
    )

    approver_id = fields.Many2one(
        "res.users",
        string="Approver",
        copy=False,
        readonly=True,
    )

    approved_datetime = fields.Datetime(
        string="Approved Datetime",
        copy=False,
        readonly=True,
    )

    vendor_phone_display = fields.Char(
        string="Vendor Phone",
        related="partner_id.phone",
        readonly=True,
    )

    vendor_address_display = fields.Char(
        string="Vendor Address",
        compute="_compute_vendor_address_display",
        readonly=True,
    )

    @api.depends(
        "partner_id",
        "partner_id.street",
        "partner_id.street2",
        "partner_id.city",
        "partner_id.zip",
        "partner_id.state_id",
        "partner_id.country_id",
    )
    def _compute_vendor_address_display(self):
        for order in self:
            parts = [
                order.partner_id.street,
                order.partner_id.street2,
                order.partner_id.city,
                order.partner_id.zip,
                order.partner_id.state_id.name if order.partner_id.state_id else False,
                order.partner_id.country_id.name if order.partner_id.country_id else False,
            ]
            order.vendor_address_display = ", ".join(part for part in parts if part)

    def _check_vendor_contact_info(self):
        for order in self:
            if not order.partner_id:
                raise UserError("Please select a vendor first.")
            if not order.partner_id.phone:
                raise UserError("Vendor phone is required.")
            if not order.vendor_address_display:
                raise UserError("Vendor address is required.")

    def _get_required_approval_role(self):
        self.ensure_one()

        config = self.env["approval.configuration"].search([
            ("active", "=", True),
            ("amount_from", "<=", self.amount_total),
            ("amount_to", ">=", self.amount_total),
        ], limit=1)

        if not config:
            raise UserError("No approval configuration matches this purchase order amount.")

        return config.approval_role

    def _check_user_can_approve(self):
        self.ensure_one()

        if self.approval_role_required == "manager":
            if not self.env.user.has_group("purchase_approval.group_purchase_approval_manager"):
                raise UserError("Only a Purchase Manager can approve this RFQ.")
        elif self.approval_role_required == "director":
            if not self.env.user.has_group("purchase_approval.group_purchase_approval_director"):
                raise UserError("Only a Purchase Director can approve this RFQ.")
        else:
            raise UserError("This RFQ does not have a valid approval role.")

    def _get_approver_user(self):
        self.ensure_one()

        if self.approval_role_required == "manager":
            group = self.env.ref("purchase_approval.group_purchase_approval_manager")
        elif self.approval_role_required == "director":
            group = self.env.ref("purchase_approval.group_purchase_approval_director")
        else:
            return False

        users = group.user_ids.filtered(lambda u: u.active)

        if not users:
            raise UserError("No active approver user found for this approval role.")

        return users[0]

    def _send_submit_approval_email(self, approver):
        self.ensure_one()

        approver_partner = approver.partner_id
        if not approver_partner.email:
            raise UserError("Approver email is missing.")

        email_from = self.env.user.partner_id.email or False
        if not email_from:
            raise UserError("Current user email is missing.")

        base_url = self.env["ir.config_parameter"].sudo().get_param("web.base.url")
        url = f"{base_url}/web#id={self.id}&model=purchase.order&view_type=form"

        role_label = dict(self._fields["approval_role_required"].selection).get(
            self.approval_role_required
        )

        body_html = Markup(f"""
            <div>
                <p>
                    <a href="{url}" style="
                        display:inline-block;
                        padding:10px 16px;
                        background-color:#875A7B;
                        color:white;
                        text-decoration:none;
                        border-radius:4px;
                    ">
                        View RFQ
                    </a>
                </p>

                <p>Hello {approver.name},</p>

                <p>The following RFQ has been submitted for approval.</p>

                <ul>
                    <li><strong>RFQ:</strong> {self.name or '-'}</li>
                    <li><strong>Vendor:</strong> {self.partner_id.name or '-'}</li>
                    <li><strong>Total:</strong> {self.amount_total or 0.0}</li>
                    <li><strong>Required Approval Role:</strong> {role_label or '-'}</li>
                    <li><strong>Requested By:</strong> {self.requester_id.name or '-'}</li>
                </ul>

                <p>Please review and approve or reject this RFQ in Odoo.</p>
            </div>
        """)

        mail_values = {
            "subject": f"RFQ {self.name} requires your approval",
            "email_to": approver_partner.email,
            "email_from": email_from,
            "body_html": body_html,
        }

        mail = self.env["mail.mail"].sudo().create(mail_values)
        mail.sudo().send()

    def _send_approved_email(self):
        self.ensure_one()

        requester_partner = self.requester_id.partner_id
        if not requester_partner.email:
            raise UserError("Requester email is missing.")

        email_from = self.env.user.partner_id.email or False
        if not email_from:
            raise UserError("Current user email is missing.")

        base_url = self.env["ir.config_parameter"].sudo().get_param("web.base.url")
        url = f"{base_url}/web#id={self.id}&model=purchase.order&view_type=form"

        body_html = Markup(f"""
            <div>
                <p>
                    <a href="{url}" style="
                        display:inline-block;
                        padding:10px 16px;
                        background-color:#875A7B;
                        color:white;
                        text-decoration:none;
                        border-radius:4px;
                    ">
                        View RFQ
                    </a>
                </p>

                <p>Hello {self.requester_id.name or 'User'},</p>

                <p>Your RFQ has been approved.</p>

                <ul>
                    <li><strong>RFQ:</strong> {self.name or '-'}</li>
                    <li><strong>Vendor:</strong> {self.partner_id.name or '-'}</li>
                    <li><strong>Total:</strong> {self.amount_total or 0.0}</li>
                    <li><strong>Approved By:</strong> {self.env.user.name or '-'}</li>
                </ul>

                <p>You may continue the process in Odoo.</p>
            </div>
        """)

        mail_values = {
            "subject": f"RFQ {self.name} has been approved",
            "email_to": requester_partner.email,
            "email_from": email_from,
            "body_html": body_html,
        }

        mail = self.env["mail.mail"].create(mail_values)
        mail.send()

    def _send_rejected_email(self):
        self.ensure_one()

        requester_partner = self.requester_id.partner_id
        if not requester_partner.email:
            raise UserError("Requester email is missing.")

        email_from = self.env.user.partner_id.email or False
        if not email_from:
            raise UserError("Current user email is missing.")

        base_url = self.env["ir.config_parameter"].sudo().get_param("web.base.url")
        url = f"{base_url}/web#id={self.id}&model=purchase.order&view_type=form"

        body_html = Markup(f"""
            <div>
                <p>
                    <a href="{url}" style="
                        display:inline-block;
                        padding:10px 16px;
                        background-color:#875A7B;
                        color:white;
                        text-decoration:none;
                        border-radius:4px;
                    ">
                        View RFQ
                    </a>
                </p>

                <p>Hello {self.requester_id.name or 'User'},</p>

                <p>Your RFQ has been rejected.</p>

                <ul>
                    <li><strong>RFQ:</strong> {self.name or '-'}</li>
                    <li><strong>Vendor:</strong> {self.partner_id.name or '-'}</li>
                    <li><strong>Total:</strong> {self.amount_total or 0.0}</li>
                    <li><strong>Rejected By:</strong> {self.env.user.name or '-'}</li>
                </ul>

                <p>Please review the request in Odoo.</p>
            </div>
        """)

        mail_values = {
            "subject": f"RFQ {self.name} has been rejected",
            "email_to": requester_partner.email,
            "email_from": email_from,
            "body_html": body_html,
        }

        mail = self.env["mail.mail"].create(mail_values)
        mail.send()

    def action_submit_for_approval(self):
        if not self.env.user.has_group("purchase.group_purchase_user"):
            raise UserError("You are not allowed to submit RFQ for approval.")

        for order in self:
            if order.approval_state != "draft":
                raise UserError("Only draft RFQs can be submitted for approval.")

            order._check_vendor_contact_info()
            required_role = order._get_required_approval_role()

            order.write({
                "approval_state": "to_approve",
                "approval_role_required": required_role,
                "requester_id": self.env.user.id,
                "requested_datetime": fields.Datetime.now(),
            })

            approver = order._get_approver_user()

            role_label = dict(order._fields["approval_role_required"].selection).get(required_role)

            order.message_post(
                body=Markup(
                    f"Submitted for approval.<br/>"
                    f"Required approval role: <b>{role_label}</b>"
                ),
                partner_ids=[approver.partner_id.id],
            )

            order._send_submit_approval_email(approver)

        return True

    def action_approve_order(self):
        for order in self:
            if order.approval_state != "to_approve":
                raise UserError("Only RFQs waiting for approval can be approved.")

            order._check_user_can_approve()

            order.write({
                "approval_state": "approved",
                "approver_id": self.env.user.id,
                "approved_datetime": fields.Datetime.now(),
            })

            order.message_post(
                body=Markup(f"Approved by <b>{self.env.user.name}</b>."),
                partner_ids=[order.requester_id.partner_id.id],
            )

            order._send_approved_email()

        return True

    def action_reject_order(self):
        for order in self:
            if order.approval_state != "to_approve":
                raise UserError("Only RFQs waiting for approval can be rejected.")

            order._check_user_can_approve()

            order.write({
                "approval_state": "rejected",
            })

            order.message_post(
                body=Markup(f"Rejected by <b>{self.env.user.name}</b>."),
                partner_ids=[order.requester_id.partner_id.id],
            )

            order._send_rejected_email()

        return True

    def write(self, vals):
        locked_fields = {
            "partner_id",
            "order_line",
            "currency_id",
            "date_order",
            "payment_term_id",
            "fiscal_position_id",
        }

        for order in self:
            if order.approval_state == "to_approve":
                if set(vals.keys()) & locked_fields:
                    raise UserError(
                        "You cannot modify this RFQ while it is waiting for approval."
                    )

        return super().write(vals)

    def button_confirm(self):
        for order in self:
            if order.approval_state != "approved":
                raise UserError(
                    "This purchase order cannot be confirmed until it is approved."
                )
        return super().button_confirm()
    
    def _get_reminder_users(self):
        manager_group = self.env.ref("purchase_approval.group_purchase_approval_manager")
        director_group = self.env.ref("purchase_approval.group_purchase_approval_director")

        users = (manager_group.user_ids | director_group.user_ids).filtered(lambda u: u.active)

        if not users:
            raise UserError("No active reminder users found.")

        return users

    def _send_reminder_email(self, users):
        self.ensure_one()

        partners = users.mapped("partner_id").filtered(lambda p: p.email)
        if not partners:
            return

        email_to = ",".join(partners.mapped("email"))

        email_from = self.env.user.partner_id.email or self.company_id.email or False
        if not email_from:
            return

        base_url = self.env["ir.config_parameter"].sudo().get_param("web.base.url")
        url = f"{base_url}/web#id={self.id}&model=purchase.order&view_type=form"

        role_label = dict(self._fields["approval_role_required"].selection).get(
            self.approval_role_required
        )

        body_html = f"""
            <div>
                <p>
                    <a href="{url}" style="
                        display:inline-block;
                        padding:10px 16px;
                        background-color:#875A7B;
                        color:white;
                        text-decoration:none;
                        border-radius:4px;
                    ">
                        View RFQ
                    </a>
                </p>

                <p>Hello,</p>

                <p>This is a reminder that the following RFQ is still waiting for approval.</p>

                <ul>
                    <li><strong>RFQ:</strong> {self.name or '-'}</li>
                    <li><strong>Vendor:</strong> {self.partner_id.name or '-'}</li>
                    <li><strong>Total:</strong> {self.amount_total or 0.0}</li>
                    <li><strong>Required Approval Role:</strong> {role_label or '-'}</li>
                    <li><strong>Requested Datetime:</strong> {self.requested_datetime or '-'}</li>
                </ul>

                <p>Please review this RFQ in Odoo.</p>
            </div>
        """

        mail_values = {
            "subject": f"Reminder: RFQ {self.name} is waiting for approval",
            "email_to": email_to,
            "email_from": email_from,
            "body_html": body_html,
        }

        self.env["mail.mail"].create(mail_values).send()

    @api.model
    def _cron_reminder_pending_approvals(self):
        threshold = fields.Datetime.now() - timedelta(days=3)  # 테스트용
        # 나중에 timedelta(days=3)로 변경

        orders = self.search([
            ("approval_state", "=", "to_approve"),
            ("requested_datetime", "!=", False),
            ("requested_datetime", "<=", threshold),
        ])

        for order in orders:
            reminder_users = order._get_reminder_users()
            reminder_names = ", ".join(reminder_users.mapped("name"))

            order.message_post(
                body=f"Reminder sent to: {reminder_names}."
            )

            order._send_reminder_email(reminder_users)