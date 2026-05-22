# -*- coding: utf-8 -*-
{
    'name': "Confirm Balance",

    'summary': """
       Balance Confirmation """,

    'description': """
        Partner Statement on PDF
    """,

    'author': "Nexus Inc",
    'website': "http://www.nexusgurus.com",
    'maintainer':'Nipesh Maharjan',
    'category': 'Uncategorized',
    'version': '18.0.0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'contacts', 'nexus_account_accountant'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'views/company.xml',
        'reports/report_record.xml',
        'reports/main_report.xml',
        'views/account_move.xml',
        'wizard/confirm_balance_views.xml'
    ],
} # type: ignore
