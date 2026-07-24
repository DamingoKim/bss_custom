{
    "name": "Customize Account",
    "version": "1.0",
    "category": "Accounting",
    "summary": "Customize Vendor Bills and General Ledger by Expense Category",
    "depends": [
        "account",
        "account_reports",
    ],
    "data": [
        "security/ir.model.access.csv",
        "data/expense_category_data.xml",
        "views/expense_category_views.xml",
        "views/account_move_views.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "customize_account/static/src/components/account_report/filters/expense_category_filter.xml",
        ],
    },
    "installable": True,
    "application": False,
    "license": "LGPL-3",
}