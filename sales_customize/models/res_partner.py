from odoo import api, fields, models
from odoo.exceptions import ValidationError


class ResPartner(models.Model):
    _inherit = "res.partner"

    current_rank_id = fields.Many2one(
        "sales.rank.configuration",
        string="Current Rank",
        copy=False,
        readonly=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        partners = super().create(vals_list)
        partners.action_update_customer_rank()
        return partners

    def _get_confirmed_total_bought_qty(self):
        self.ensure_one()
        sale_orders = self.env["sale.order"].search([
            ("partner_id", "=", self.id),
            ("state", "in", ["sale", "done"]),
        ])
        return sum(sale_orders.mapped("order_line.product_uom_qty"))

    def action_update_customer_rank(self):
        Rank = self.env["sales.rank.configuration"]
        active_ranks = Rank.search(
            [("active", "=", True)],
            order="sequence asc, id asc",
        )
        default_rank = Rank.search([
            ("is_default", "=", True),
            ("active", "=", True),
        ], limit=1)

        for partner in self:
            total_qty = partner._get_confirmed_total_bought_qty()
            matched_rank = False

            for rank in active_ranks:
                matched_line = rank._match_total_qty(total_qty)
                if matched_line:
                    partner.current_rank_id = rank.id
                    matched_rank = True
                    break

            if not matched_rank:
                partner.current_rank_id = default_rank.id if default_rank else False

    @api.model
    def cron_update_customer_ranks(self):
        customers = self.search([("customer_rank", ">", 0)])
        customers.action_update_customer_rank()

    @api.model
    def action_set_default_rank_to_blank_partners(self):
        default_rank = self.env["sales.rank.configuration"].search([
            ("is_default", "=", True),
            ("active", "=", True),
        ], limit=1)

        if not default_rank:
            raise ValidationError("Please configure one active default rank first.")

        partners = self.search([
            ("customer_rank", ">", 0),
            ("current_rank_id", "=", False),
        ])

        for partner in partners:
            partner.action_update_customer_rank()