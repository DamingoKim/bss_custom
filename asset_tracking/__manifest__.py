{
    'name': 'Asset Tracker',
    'version': '1.0',
    'depends': ['base'],
    'author': 'CK',
    'data': [
        'security/ir.model.access.csv',
        'data/asset_tracking_sequence.xml',
        'views/asset_tracking_transfer_views.xml',
        'views/asset_tracking_asset_views.xml',
        'views/asset_tracking_branch_views.xml',
        'views/asset_tracking_menus.xml',
    ],
    'images': ['data/icon.png'],
    'application': True,
    'installable': True,
    'license': 'LGPL-3',
}