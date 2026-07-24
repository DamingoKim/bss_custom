from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    crm_manual_probability = fields.Boolean(
        string="Manual Probability",
        config_parameter="crm_opp_automation.crm_manual_probability",
        help="If enabled, CRM opportunity probability will not be automatically updated when the stage changes.",
    )