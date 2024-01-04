# -*- coding: utf-8 -*-
{
    'name': 'Partner Report',
    'version': '16.0.0.0',
    'category': 'Reporting',
    'sequence': 15,
    'summary': 'Partner ledger with product',
    'description': """
        Make report available in partner's portal view
    """,
    'data':[
        'security/ir.model.access.csv',
        'wizards/partner_report.xml',
        'reports/partner_detailed_report.xml',
        'views/partner_portal_statement.xml',
    ],
    'author': '10 Orbits pvt. ltd.',
    'depends': [
        'account_accountant','portal','web'
    ],
    'assets': {
        'web.assets_frontend': [
            'custom_account_reports/static/src/*.css',
        ],
    },
    'application': True,
}
