from odoo import api, fields, models


class CrmSalesKpiDashboardWizard(models.TransientModel):
    _name = "crm.sales.kpi.dashboard.wizard"
    _description = "CRM Sales KPI Dashboard"

    total_kpi_records = fields.Integer(
        string="Total KPI Records",
        readonly=True,
    )

    total_leads_handled = fields.Integer(
        string="Total Leads Handled",
        readonly=True,
    )

    total_opportunities_won = fields.Integer(
        string="Total Opportunities Won",
        readonly=True,
    )

    total_revenue_achieved = fields.Monetary(
        string="Total Revenue Achieved",
        readonly=True,
        currency_field="company_currency_id",
    )

    total_activities_completed = fields.Integer(
        string="Total Activities Completed",
        readonly=True,
    )

    average_response_time = fields.Float(
        string="Average Response Time (Hours)",
        readonly=True,
    )

    average_kpi_score = fields.Float(
        string="Average KPI Score",
        readonly=True,
    )

    top_salesperson_id = fields.Many2one(
        "res.users",
        string="Top Salesperson",
        readonly=True,
    )

    top_kpi_score = fields.Float(
        string="Top KPI Score",
        readonly=True,
    )

    company_id = fields.Many2one(
        "res.company",
        string="Company",
        default=lambda self: self.env.company,
        readonly=True,
    )

    company_currency_id = fields.Many2one(
        related="company_id.currency_id",
        string="Currency",
        readonly=True,
    )

    @api.model
    def default_get(self, fields_list):
        result = super().default_get(fields_list)

        kpis = self.env["crm.sales.kpi"].search([
            ("company_id", "=", self.env.company.id),
        ])

        total_kpi_records = len(kpis)
        total_leads_handled = sum(kpis.mapped("leads_handled"))
        total_opportunities_won = sum(kpis.mapped("opportunities_won"))
        total_revenue_achieved = sum(kpis.mapped("revenue_achieved"))
        total_activities_completed = sum(kpis.mapped("activities_completed"))

        response_times = [
            kpi.average_response_time
            for kpi in kpis
            if kpi.average_response_time
        ]

        kpi_scores = [
            kpi.kpi_score
            for kpi in kpis
            if kpi.kpi_score
        ]

        average_response_time = (
            sum(response_times) / len(response_times)
            if response_times
            else 0.0
        )

        average_kpi_score = (
            sum(kpi_scores) / len(kpi_scores)
            if kpi_scores
            else 0.0
        )

        top_kpi = kpis.sorted(
            key=lambda record: record.kpi_score,
            reverse=True,
        )[:1]

        result.update({
            "total_kpi_records": total_kpi_records,
            "total_leads_handled": total_leads_handled,
            "total_opportunities_won": total_opportunities_won,
            "total_revenue_achieved": total_revenue_achieved,
            "total_activities_completed": total_activities_completed,
            "average_response_time": average_response_time,
            "average_kpi_score": average_kpi_score,
            "top_salesperson_id": top_kpi.salesperson_id.id if top_kpi else False,
            "top_kpi_score": top_kpi.kpi_score if top_kpi else 0.0,
            "company_id": self.env.company.id,
        })

        return result