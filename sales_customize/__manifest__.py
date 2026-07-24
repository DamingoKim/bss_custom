{
    "name": "Sales Customize",
    "version": "1.0",
    "category": "Customize",
    "author": "CK",
    "license": "LGPL-3",
    "depends": [
        "base", "sale"
    ],
    "images": ["static/mark.png"],
    "data": [
        "security/security.xml",
        "security/ir.model.access.csv",
        "views/rank_configuration_views.xml",
        "views/res_partner_views.xml",
        "views/sales_order_views.xml",
        "views/approval_configuration_views.xml",
        "data/cron_data.xml",
    ],
    "installable": True,
    "application": False,
}