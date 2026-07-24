from dateutil.relativedelta import relativedelta

from odoo import api, fields, models


class CrmSalesKpi(models.Model):
    _name = "crm.sales.kpi"
    _description = "CRM Sales KPI"
    _order = "period_start desc, ranking asc, kpi_score desc"

    salesperson_id = fields.Many2one(
        "res.users",
        string="Salesperson",
        required=True,
        index=True,
    )

    period_start = fields.Date(
        string="Period Start",
        required=True,
        index=True,
    )

    period_end = fields.Date(
        string="Period End",
        required=True,
        index=True,
    )

    leads_handled = fields.Integer(
        string="Leads Handled",
        readonly=True,
    )

    opportunities_won = fields.Integer(
        string="Opportunities Won",
        readonly=True,
    )

    revenue_achieved = fields.Monetary(
        string="Revenue Achieved",
        readonly=True,
        currency_field="company_currency_id",
    )

    activities_completed = fields.Integer(
        string="Activities Completed",
        readonly=True,
    )

    average_response_time = fields.Float(
        string="Avg. Response Time (hours)",
        readonly=True,
        help="Average response time in hours. This can be improved later with activity history logic.",
    )

    kpi_score = fields.Float(
        string="KPI Score",
        readonly=True,
    )

    ranking = fields.Integer(
        string="Ranking",
        readonly=True,
    )

    company_id = fields.Many2one(
        "res.company",
        string="Company",
        default=lambda self: self.env.company,
        required=True,
    )

    company_currency_id = fields.Many2one(
        related="company_id.currency_id",
        string="Currency",
        readonly=True,
    )

    @api.model
    def _get_current_month_period(self):
        today = fields.Date.context_today(self)
        period_start = today.replace(day=1)
        period_end = period_start + relativedelta(months=1, days=-1)
        return period_start, period_end

    @api.model
    def _calculate_kpi_score(self, leads_handled, opportunities_won, revenue_achieved, activities_completed):
        return (
            leads_handled
            + (opportunities_won * 20)
            + (revenue_achieved / 1000.0)
            + (activities_completed * 2)
        )

    @api.model
    def action_open_generate_wizard(self, *args):
        return {
            "type": "ir.actions.act_window",
            "name": "Generate CRM Sales KPIs",
            "res_model": "crm.sales.kpi.generate.wizard",
            "view_mode": "form",
            "target": "new",
        }

    @api.model
    def action_generate_current_month_kpis(self, *args):
        period_start, period_end = self._get_current_month_period()
        return self.action_generate_kpis_for_period(period_start, period_end)

    @api.model
    def action_generate_kpis_for_period(self, period_start, period_end):
        period_start = fields.Date.to_date(period_start)
        period_end = fields.Date.to_date(period_end)

        next_day_after_period_end = period_end + relativedelta(days=1)

        period_start_dt = fields.Datetime.to_datetime(period_start)
        period_end_exclusive_dt = fields.Datetime.to_datetime(next_day_after_period_end)

        salespersons = self.env["res.users"].search([])
        generated_kpis = self.env["crm.sales.kpi"]

        for user in salespersons:
            leads = self.env["crm.lead"].search([
                ("user_id", "=", user.id),
                ("create_date", ">=", period_start_dt),
                ("create_date", "<", period_end_exclusive_dt),
            ])

            if not leads:
                continue

            won_leads = leads.filtered(lambda lead: lead.won_status == "won")

            leads_handled = len(leads)
            opportunities_won = len(won_leads)
            revenue_achieved = sum(won_leads.mapped("expected_revenue"))
            activities_completed = self._get_completed_activities_count(
                user,
                period_start_dt,
                period_end_exclusive_dt,
            )
            average_response_time = self._get_average_response_time(
                leads,
                user,
            )

            kpi_score = self._calculate_kpi_score(
                leads_handled,
                opportunities_won,
                revenue_achieved,
                activities_completed,
            )

            existing_kpi = self.search([
                ("salesperson_id", "=", user.id),
                ("period_start", "=", period_start),
                ("period_end", "=", period_end),
                ("company_id", "=", self.env.company.id),
            ], limit=1)

            values = {
                "salesperson_id": user.id,
                "period_start": period_start,
                "period_end": period_end,
                "leads_handled": leads_handled,
                "opportunities_won": opportunities_won,
                "revenue_achieved": revenue_achieved,
                "activities_completed": activities_completed,
                "average_response_time": average_response_time,
                "kpi_score": kpi_score,
                "company_id": self.env.company.id,
            }

            if existing_kpi:
                existing_kpi.write(values)
                generated_kpis |= existing_kpi
            else:
                generated_kpis |= self.create(values)

        self._update_rankings(period_start, period_end)

        if not generated_kpis:
            return {
                "type": "ir.actions.client",
                "tag": "display_notification",
                "params": {
                    "title": "No KPI Records Generated",
                    "message": "No CRM leads/opportunities were found for the selected period with a salesperson assigned.",
                    "type": "warning",
                    "sticky": False,
                },
            }

        return self.env.ref("crm_sales_kpi.crm_sales_kpi_action").read()[0]

    @api.model
    def _update_rankings(self, period_start, period_end):
        kpis = self.search([
            ("period_start", "=", period_start),
            ("period_end", "=", period_end),
            ("company_id", "=", self.env.company.id),
        ], order="kpi_score desc")

        rank = 1
        for kpi in kpis:
            kpi.ranking = rank
            rank += 1

    @api.model
    def _get_completed_activities_count(self, user, period_start_dt, period_end_exclusive_dt):
        activities = self.env["mail.activity"].with_context(active_test=False).search([
            ("res_model", "=", "crm.lead"),
            ("user_id", "=", user.id),
            ("date_done", ">=", period_start_dt),
            ("date_done", "<", period_end_exclusive_dt),
        ])

        return len(activities)
    
    @api.model
    def _get_average_response_time(self, leads, user):
        """
        Calculate average response time in hours.

        Definition:
        Lead create_date -> first completed CRM activity date_done
        for the same salesperson.
        """
        response_times = []

        for lead in leads:
            if not lead.create_date:
                continue

            first_done_activity = self.env["mail.activity"].with_context(active_test=False).search([
                ("res_model", "=", "crm.lead"),
                ("res_id", "=", lead.id),
                ("user_id", "=", user.id),
                ("date_done", "!=", False),
            ], order="date_done asc, id asc", limit=1)

            if not first_done_activity:
                continue

            lead_create_date = lead.create_date.date()
            first_response_date = first_done_activity.date_done

            days_difference = (first_response_date - lead_create_date).days

            if days_difference < 0:
                days_difference = 0

            response_times.append(days_difference * 24.0)

        if not response_times:
            return 0.0

        return sum(response_times) / len(response_times) / 100.0