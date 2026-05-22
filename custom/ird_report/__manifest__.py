# -*- coding: utf-8 -*-
{
    'name': "Matrialized Report IRD",

    'summary': """
        Short (1 phrase/line) summary of the module's purpose, used as
        subtitle on modules listing or apps.openerp.com""",

    'description': """
        Long description of module's purpose
    """,

    'author': "Nexus Incorporation",
    'website': "http://www.nexusgurus.com",
    'category': 'Uncategorized',
    'version': '18.0.0.1',
    'depends': ['base', 'account', 'web','sale_management','mode_of_payment'],
    'data': [
        'security/ir.model.access.csv',
        'reports/ird_report.xml',
        'views/views.xml',
        'reports/paper_format.xml',
    ],
    'license': 'AGPL-3',
}