{
    'name': 'Inventory Stock Notification',
    'version': '1.0',
    'category': 'Stock',
    'author': 'CK',
    'depends': ['stock', 'mail'],
    'data': [
        'data/ir_cron_data.xml',
        'views/product_product_views.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}