{
    "name": "Purchase Approval",
    "version": "1.0",
    "author": "CK",
    "category": "Sales",
    "depends": ["purchase", "mail"],
    "data": [
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/approval_configuration_views.xml',
        'views/purchase_order_views.xml',
        'views/approval_menu.xml',
        'data/cron_data.xml',
    ],
    "installable": True,
    "application": False,
    "license": "LGPL-3",
}