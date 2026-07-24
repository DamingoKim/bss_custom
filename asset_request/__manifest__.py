{
    "name": "Assets Management",
    "version": "1.0",
    "depends": ["base",
                "hr",
                "mail",
                "account_asset",
                ],
    "data": [
        "security/asset_request_security.xml",
        "security/ir.model.access.csv",
        "data/asset_request_sequence.xml",
        "views/asset_request_views.xml",
        "views/asset_assignment_wizard_views.xml",
        "views/asset_request_report_views.xml",
    ],
    "images": ["data/icon.png"],
    "installable": True,
    "application": True,
    "license": "LGPL-3"
}