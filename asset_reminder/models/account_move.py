from odoo import models, fields
from markupsafe import Markup


class AccountMove(models.Model):
    _inherit = "account.move"

    depreciation_reminder_sent = fields.Boolean(
        string="Depreciation Reminder Sent",
        default=False,
        copy=False,
    )

    def _cron_check_depreciation_reminder(self):
        depreciation_moves = self.search([
            ("depreciation_reminder_sent", "=", False),
            ("depreciation_value", ">", 0),
            ("state", "=", "posted"),
        ])

        for move in depreciation_moves:
            depreciation_value = move.depreciation_value or 0.0
            remaining_value = move.asset_remaining_value or 0.0

            if depreciation_value <= 0:
                continue

            if remaining_value <= 0:
                continue

            if remaining_value <= depreciation_value:
                move._send_depreciation_internal_notification(
                    depreciation_value=depreciation_value,
                    remaining_value=remaining_value,
                )

                move.depreciation_reminder_sent = True

    def _send_depreciation_internal_notification(
        self,
        depreciation_value,
        remaining_value,
    ):
        for move in self:
            user = move.create_uid

            if not user:
                continue

            if user.partner_id:
                move.message_subscribe(
                    partner_ids=[user.partner_id.id]
                )

                move.message_post(
                    body=Markup(
                        f"<b>Asset Depreciation Reminder</b><br/>"
                        f"The journal entry <b>{move.name}</b> is close to full depreciation.<br/><br/>"
                        f"<b>Depreciation Value:</b> {depreciation_value}<br/>"
                        f"<b>Remaining Value:</b> {remaining_value}<br/><br/>"
                        f"Please review this asset and plan replacement if needed."
                    ),
                    partner_ids=[user.partner_id.id],
                    message_type="comment",
                    subtype_xmlid="mail.mt_comment",
                )

            move.activity_schedule(
                "mail.mail_activity_data_todo",
                user_id=user.id,
                summary="Check depreciation",
                note=Markup(
                    f"The journal entry <b>{move.name}</b> is close to full depreciation.<br/>"
                    f"Depreciation Value: {depreciation_value}<br/>"
                    f"Remaining Value: {remaining_value}<br/>"
                    f"Please review this asset and plan replacement if needed."
                ),
            )