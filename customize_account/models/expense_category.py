from odoo import fields, models


class AccountExpenseCategory(models.Model):
    _name = "account.expense.category"
    _description = "Expense Category"
    _order = "name"

    name = fields.Char(
        string="Name",
        required=True,
    )

    active = fields.Boolean(
        string="Active",
        default=True,
    )