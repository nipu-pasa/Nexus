{
    'name': 'Auto MRP Sync',
    'version': '18.0.0.1',
    "summary": "Auto-create manufacturing order in DB B when order are posted in DB A via XML-RPC.",
    "category": "Accounting",
    "author": "Nexusgurus",
    "maintainers": "Nipesh Maharjan",
    "license": "LGPL-3",
    "depends": ["mrp","auto_sync_billing","bom_plan_number","mrp_contractor_pricelist",'mrp','stock'],
    "data": [
        "security/ir.model.access.csv",
        "views/mrp_production.xml"
    ],
    "application": False,
    "installable": True,
} # type: ignore
