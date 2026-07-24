from odoo import models
from odoo.fields import Domain


class AccountReport(models.Model):
    _inherit = "account.report"

    def _is_general_ledger_report(self):
        self.ensure_one()

        external_ids = self.get_external_id()
        report_xmlid = external_ids.get(self.id, "")

        return (
            "general_ledger" in report_xmlid
            or self.name == "General Ledger"
        )

    def _init_options_custom(self, options, previous_options):
        super()._init_options_custom(options, previous_options)

        is_general_ledger = self._is_general_ledger_report()
        options["filter_expense_category"] = is_general_ledger

        previous_expense_category_ids = []
        if previous_options:
            previous_expense_category_ids = previous_options.get("expense_category_ids") or []

        clean_ids = []
        for category_id in previous_expense_category_ids:
            if isinstance(category_id, dict):
                category_id = category_id.get("id")

            try:
                clean_ids.append(int(category_id))
            except (TypeError, ValueError):
                continue

        selected_expense_categories = self.env["account.expense.category"].browse(clean_ids).exists()

        options["expense_category_ids"] = selected_expense_categories.ids
        options["selected_expense_category_names"] = selected_expense_categories.mapped("name")

        if is_general_ledger:
            expense_categories = self.env["account.expense.category"].search([])
        else:
            expense_categories = self.env["account.expense.category"].browse()

        options["available_expense_categories"] = [
            {
                "id": category.id,
                "name": category.name,
                "selected": category.id in selected_expense_categories.ids,
            }
            for category in expense_categories
        ]

    def _get_options_domain(self, options, date_scope):
        domain = super()._get_options_domain(options, date_scope)

        expense_category_ids = options.get("expense_category_ids") or []

        if options.get("filter_expense_category") and expense_category_ids:
            domain &= Domain("expense_category_id", "in", expense_category_ids)

        return domain