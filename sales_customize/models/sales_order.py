from odoo import api, fields, models
from odoo.exceptions import ValidationError


class SaleOrder(models.Model):
    _inherit = "sale.order"

    customer_rank_id = fields.Many2one(
        "sales.rank.configuration",
        string="Customer Rank",
        compute="_compute_customer_rank_id",
        store=True,
    )
    approver_line_ids = fields.One2many(
        "sale.order.approver.line",
        "order_id",
        string="Approvers",
        copy=False,
    )
    approval_state = fields.Selection(
        [
            ("not_started", "Not Started"),
            ("in_progress", "In Progress"),
            ("approved", "Approved"),
            ("refused", "Refused"),
        ],
        string="Approval Status",
        default="not_started",
        copy=False,
    )

    @api.depends("partner_id", "order_line.product_uom_qty", "state")
    def _get_partner_total_bought_qty(self):
        self.ensure_one()

        if not self.partner_id:
            return 0.0

        sale_order_lines = self.env["sale.order.line"].search([
            ("order_id.partner_id", "=", self.partner_id.id),
            ("order_id.state", "in", ["sale", "done"]),
            ("order_id.id", "!=", self.id),
        ])

        return sum(sale_order_lines.mapped("product_uom_qty"))
    
    @api.onchange("product_uom_qty")
    def _onchange_product_uom_qty_update_order_rank(self):
        if self.order_id:
            self.order_id._apply_rank_discount_to_lines()

    def _get_rank_from_total_bought_qty(self):
        self.ensure_one()

        if not self.partner_id:
            return False

        total_qty = self._get_partner_total_bought_qty()

        rank_configs = self.env["sales.rank.configuration"].search(
            [("active", "=", True)],
            order="sequence asc, id asc",
        )

        matched_rank = False
        for rank in rank_configs:
            if rank._match_total_qty(total_qty):
                matched_rank = rank
                break

        if matched_rank:
            if self.partner_id.current_rank_id != matched_rank:
                self.partner_id.current_rank_id = matched_rank.id
            return matched_rank

        default_rank = self.env["sales.rank.configuration"].search([
            ("is_default", "=", True),
            ("active", "=", True),
        ], limit=1)

        if default_rank and self.partner_id.current_rank_id != default_rank:
            self.partner_id.current_rank_id = default_rank.id

        return default_rank

    @api.depends("partner_id", "order_line.product_uom_qty", "state")
    def _compute_customer_rank_id(self):
        for order in self:
            order.customer_rank_id = order._get_rank_from_total_bought_qty()

    def _assign_default_rank_to_partner_if_missing(self):
        for order in self:
            if not order.partner_id:
                continue

            rank = order._get_rank_from_total_bought_qty()
            if rank:
                order.partner_id.current_rank_id = rank.id

    def _apply_rank_discount_to_lines(self):
        for order in self:
            rank = order._get_rank_from_total_bought_qty()
            discount = rank.discount_percentage if rank else 0.0

            for line in order.order_line:
                line.discount = discount

    def _prepare_approver_line_vals(self):
        self.ensure_one()
        configs = self.env["sales.approval.configuration"].search(
            [("active", "=", True)],
            order="sequence asc, id asc",
        )

        vals_list = []
        for config in configs:
            vals_list.append((0, 0, {
                "approver_id": config.approver_id.id,
                "sequence": config.sequence,
                "state": "pending",
            }))
        return vals_list

    def _generate_approver_lines(self):
        for order in self:
            if order.approver_line_ids:
                continue

            approver_vals = order._prepare_approver_line_vals()
            if approver_vals:
                order.approver_line_ids = approver_vals
                order.approval_state = "in_progress"
            else:
                order.approval_state = "not_started"

    def _get_next_pending_approver_line(self):
        self.ensure_one()
        return self.approver_line_ids.filtered(
            lambda line: line.state == "pending"
        )[:1]

    def _check_all_approvers_approved(self):
        self.ensure_one()
        return bool(self.approver_line_ids) and all(
            line.state == "approved" for line in self.approver_line_ids
        )

    def _action_approve_line(self, line):
        self.ensure_one()

        if line.order_id != self:
            raise ValidationError("This approver line does not belong to this sale order.")

        if line.state != "pending":
            raise ValidationError("Only pending approver lines can be approved.")

        next_line = self._get_next_pending_approver_line()
        if not next_line or next_line != line:
            raise ValidationError("Approvers must approve in sequence order.")

        if line.approver_id != self.env.user:
            raise ValidationError("Only the assigned approver can approve this step.")

        line.write({
            "state": "approved",
            "action_date": fields.Datetime.now(),
        })

        if self._check_all_approvers_approved():
            self.approval_state = "approved"
        else:
            self.approval_state = "in_progress"

    def _action_refuse_line(self, line):
        self.ensure_one()

        if line.order_id != self:
            raise ValidationError("This approver line does not belong to this sale order.")

        if line.state != "pending":
            raise ValidationError("Only pending approver lines can be refused.")

        next_line = self._get_next_pending_approver_line()
        if not next_line or next_line != line:
            raise ValidationError("Approvers must refuse in sequence order.")

        if line.approver_id != self.env.user:
            raise ValidationError("Only the assigned approver can refuse this step.")

        line.write({
            "state": "refused",
            "action_date": fields.Datetime.now(),
        })

        self.approval_state = "refused"
        self.action_cancel()

    def action_reset_approval_to_draft(self):
        for order in self:
            order.approver_line_ids.unlink()
            order._generate_approver_lines()
            order.approval_state = "in_progress" if order.approver_line_ids else "not_started"
            order.write({"state": "draft"})

    @api.onchange("partner_id")
    def _onchange_partner_id_apply_rank_discount(self):
        self._assign_default_rank_to_partner_if_missing()
        self._apply_rank_discount_to_lines()

    @api.onchange("order_line")
    def _onchange_order_line_apply_rank_discount(self):
        self._assign_default_rank_to_partner_if_missing()
        self._apply_rank_discount_to_lines()

    @api.model_create_multi
    def create(self, vals_list):
        orders = super().create(vals_list)
        orders._assign_default_rank_to_partner_if_missing()
        orders._apply_rank_discount_to_lines()
        orders._generate_approver_lines()
        return orders

    def write(self, vals):
        result = super().write(vals)
        if "partner_id" in vals or "order_line" in vals:
            self._assign_default_rank_to_partner_if_missing()
            self._apply_rank_discount_to_lines()
        return result

    def action_confirm(self):
        for order in self:
            order._assign_default_rank_to_partner_if_missing()
            order._apply_rank_discount_to_lines()

            if order.approver_line_ids:
                if order.approval_state != "approved":
                    raise ValidationError("You can confirm the sale order only after all approvers have approved.")
        return super().action_confirm()