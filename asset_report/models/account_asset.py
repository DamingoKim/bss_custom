from odoo import models


class AccountAsset(models.Model):
    _inherit = "account.asset"

    def _get_selected_asset_report_lines(self):
        report_lines = []

        for asset in self:
            report_lines.append({
                "asset_name": asset.name or "",
                "gross_value": asset.original_value or 0.0,
                "residual_value": asset.value_residual or 0.0,
                "status": asset.state or "",
            })

        return report_lines        