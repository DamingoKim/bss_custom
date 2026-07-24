from odoo import fields, models


class AccountMove(models.Model):
    _inherit = "account.move"

    expense_category_id = fields.Many2one(
        comodel_name="account.expense.category",
        string="Expense Category",
        copy=False,
    )

    def _post(self, soft=True):
        posted_moves = super()._post(soft=soft)

        for move in posted_moves:
            if move.move_type == "in_invoice" and move.expense_category_id:
                move.line_ids.write({
                    "expense_category_id": move.expense_category_id.id,
                })

        return posted_moves


class AccountMoveLine(models.Model):
    _inherit = "account.move.line"

    expense_category_id = fields.Many2one(
        comodel_name="account.expense.category",
        string="Expense Category",
        copy=False,
        index=True,
    )