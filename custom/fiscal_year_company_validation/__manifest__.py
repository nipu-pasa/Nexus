# -*- coding: utf-8 -*-
{
    'name': "Default Fiscal Year on Company.",
    'version': '18.0.1.0',
    'summary': """
        Default Fiscal Year on Company.""",
    'description': """
        Default Fiscal Year on Company.
    """,
    'author': "Nexus Incorporation",
    'website': "www.nexusgurs.com",
    'maintainer': "Nipesh Maharjan",
    'category': 'Accounting',
    'depends': ['account','nexus_account_accountant'],
    'data': [
        'security/ir.model.access.csv',
        'views/res_config.xml'
    ],
    'license': 'LGPL-3',
}