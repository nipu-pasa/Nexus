{
    'name': 'Auto Sync Billing',
    'version': '18.0.0.1',
     "summary": "Auto-create invoices in DB B when invoices are posted in DB A via JSON-RPC.",
    "category": "Accounting",
    "author": "Nexusgurus",
    "maintainers": "Nipesh Maharjan",
    "license": "LGPL-3",
    "depends": ["account","base_automation","ird_feature"],
    "data": [
        "security/ir.model.access.csv",
        'views/res_config_settings.xml',
        "views/account_journal.xml",
    ],
    "application": False,
    "installable": True,
} # type: ignore
