# -*- coding: utf-8 -*-
{
    'name': "Landed Cost Excel Report",
    'version': '18.0.1.0',
    'summary': """
        Get the Overall Landed Cost Report.""",
    'description': """
        Get the Overall Landed Cost Report
    """,
    'author': "NexusGurus",
    'website': "www.nexusgurus.com",
    'maintainer': "Nipesh Maharjan",
    'category': 'Warehouse',
    'depends': ['base','report_xlsx','stock','stock_account','nexus_account_accountant'],
    'external_dependencies': {'python': ['nepali_datetime']},
    'data': [
        'security/ir.model.access.csv',
        'wizard/landed_cost_wizard.xml'
    ],
    'license': 'OPL-1',
    'installable': True,
    'auto_install': False,
    'application': False,
}