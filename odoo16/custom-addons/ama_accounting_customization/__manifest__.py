# -*- coding: utf-8 -*-
{
    'name': 'AMA Accounting Customization',
    'version': '16.0.0.0',
    'summary': 'Minor AMA Accounting Customization',
    'description': """Minor AMA Accounting Customization""",
    'author': 'Nexus Incorporation Pvt. Ltd.',
    'maintainer': "Dipak Kumar Thakur , Nipesh Maharjan",
    'data':[
        'security/ir.model.access.csv',
        'views/account_move.xml',
        'views/sale_order.xml',
    ],
    'depends': [
        'account','membership', 'sale_subscription'
        ],
    'application': True,
}
