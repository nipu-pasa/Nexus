# -*- coding: utf-8 -*-
{
    'name': "AMA Customization",
    'summary': """ Customization of AMA""",
    'description': """
        Customization of our AMA Client
    """,
    'author': "NEXUS",
    'website': "https://www.nexus.com",
    'version': '0.27',
    'depends': [
        'base',
        'crm',
        'membership',
        'sale_subscription',
        # 'contact',
        ],
    'data': [
        #views
        'views/customize.xml',
        #security
            
        ],
    'demo': [
    ],
    'application': True,

    'license': 'OPL-1',
}