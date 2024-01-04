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
        'ama_membership',
        'sale_subscription',
        'ama_subscription_customization',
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

    'assets' : {
        'point_of_sale.assets' : [ 
        'ama_customization_test/static/src/xml/pos.xml',
        ],
    }
}