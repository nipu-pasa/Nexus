# -*- coding: utf-8 -*-

{
    "name" : "Financial Reports For Division Enterprise Edition Odoo",
    "version" : "18.0.0.0",
    "category" : "Accounting",
    'summary': 'Multiple division Management Multi division report division Invoicing division financial division wise accounting reports division reports division Accounting statement Financial division Reports Multi division accounting report division financial reports division filter report',
    "description": """
      Multiple division Management Multi division report division Invoicing division financial division wise accounting reports division reports division Accounting statement Financial division Reports Multi division accounting report division financial reports division filter report
    """,
    "author": "Nexus Incorporation",
    "maintainer": "Nipesh Maharjan",
    "depends" : ['account', 'nexus_account_accountant', 'nexus_account_reports', 'division'],
    "data": [],
    'assets': {
        'web.assets_backend': [
          'division_accounting_report/static/src/xml/control_panel_inherit.xml',
        ],
    },
    "auto_install": False,
    "installable": True,
    'license' : 'OPL-1',
} # type: ignore
