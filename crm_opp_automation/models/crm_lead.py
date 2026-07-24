from odoo import models


class CrmLead(models.Model):
    _inherit = "crm.lead"

    def _is_global_manual_probability_enabled(self):
        """
        Check CRM Settings.

        If this returns True:
        - The system must not automatically update opportunity probability.
        """
        value = self.env["ir.config_parameter"].sudo().get_param(
            "crm_opp_automation.crm_manual_probability"
        )
        return value in ("True", "true", "1")

    def _get_probability_by_stage(self, stage):
        """
        Return probability based on the CRM stage name.
        """
        if not stage:
            return False

        stage_name = (stage.name or "").strip().lower()

        stage_probability_map = {
            "new": 10.0,
            "qualified": 30.0,
            "proposal": 60.0,
            "proposition": 60.0,
            "negotiation": 80.0,
            "won": 100.0,
        }

        return stage_probability_map.get(stage_name, False)

    def _apply_stage_probability(self):
        """
        Apply automatic probability based on the current stage.
        """
        for lead in self:
            probability = lead._get_probability_by_stage(lead.stage_id)

            if probability is False:
                continue

            lead.with_context(skip_auto_probability=True).write({
                "probability": probability,
            })

    def write(self, vals):
        """
        Override write() so that when stage_id changes,
        probability updates automatically unless global manual probability mode is enabled.
        """
        result = super().write(vals)

        if self.env.context.get("skip_auto_probability"):
            return result

        if "stage_id" in vals and not self._is_global_manual_probability_enabled():
            self._apply_stage_probability()

        return result