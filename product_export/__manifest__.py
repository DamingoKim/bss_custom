{
    "name": "Product Export",
    "version": "1.0",
    "author": "CK",
    "category": "Tools",
    "depends": ["product"],
    "data": [
        'security/ir.model.access.csv',
        'views/product_import_wizard_views.xml',
        'views/product_template_form_views.xml',
    ],
    "installable": True,
    "application": False,
    "license": "LGPL-3",
}