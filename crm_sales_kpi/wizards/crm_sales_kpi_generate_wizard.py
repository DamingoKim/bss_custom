from dateutil.relativedelta import relativedelta

from odoo import fields, models
from odoo.exceptions import UserError


class CrmSalesKpiGenerateWizard(models.TransientModel):
    _name = "crm.sales.kpi.generate.wizard"
    _description = "Generate CRM Sales KPI Wizard"

    period_start = fields.Date(
        string="Period Start",
        required=True,
        default=lambda self: fields.Date.context_today(self).replace(day=1),
    )

    period_end = fields.Date(
        string="Period End",
        required=True,
        default=lambda self: fields.Date.context_today(self).replace(day=1) + relativedelta(months=1, days=-1),
    )

    def action_generate_kpis(self):
        self.ensure_one()

        if self.period_end < self.period_start:
            raise UserError("Period End cannot be earlier than Period Start.")

        return self.env["crm.sales.kpi"].action_generate_kpis_for_period(
            self.period_start,
            self.period_end,
        )