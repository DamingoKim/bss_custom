{
    "name": "CRM Sales KPI",
    "version": "1.0",
    "author": "CK",
    "depends": ["crm", "web"],
    "data": [
        "security/ir.model.access.csv",
        "views/crm_sales_kpi_generate_wizard_views.xml",
        "views/crm_sales_kpi_dashboard_wizard_views.xml",
        "views/crm_sales_kpi_views.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "crm_sales_kpi/static/src/js/crm_sales_kpi_dashboard.js",
            "crm_sales_kpi/static/src/xml/crm_sales_kpi_dashboard.xml",
            "crm_sales_kpi/static/src/scss/crm_sales_kpi_dashboard.scss",
            ],
    },
    "installable": True,
    "application": False,
    "license": "LGPL-3",
}