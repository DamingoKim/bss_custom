from odoo import api, fields, models


class CrmLead(models.Model):
    _inherit = "crm.lead"

    health_status = fields.Selection(
        selection=[
            ("healthy", "Healthy"),
            ("warning", "Warning"),
            ("risky", "Risky"),
        ],
        string="Health Status",
        compute="_compute_performance_metrics",
        store=True,
    )

    kpi_score = fields.Float(
        string="KPI Score",
        compute="_compute_performance_metrics",
        store=True,
    )

    @api.depends("probability", "user_id")
    def _compute_performance_metrics(self):
        for lead in self:
            lead.health_status = lead._get_health_status_by_probability()
            lead.kpi_score = lead._get_latest_salesperson_kpi_score()

    def _get_health_status_by_probability(self):
        self.ensure_one()

        if self.probability >= 70:
            return "healthy"

        if self.probability >= 40:
            return "warning"

        return "risky"

    def _get_latest_salesperson_kpi_score(self):
        self.ensure_one()

        if not self.user_id:
            return 0.0

        latest_kpi = self.env["crm.sales.kpi"].search([
            ("salesperson_id", "=", self.user_id.id),
            ("company_id", "=", self.env.company.id),
        ], order="period_start desc, id desc", limit=1)

        return latest_kpi.kpi_score if latest_kpi else 0.0