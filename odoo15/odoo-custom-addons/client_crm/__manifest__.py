# -*- coding: utf-8 -*-
{
    'name': "CRM Customization",
    'summary': """ Customization of CRM""",
    'description': """
        Customization of Customer Relationship Management
    """,
    'author': "Nexus Incorporation Pvt. Ltd.",
    'website': "https://www.nexusgurus.com",
    'version': '0.27',
    'maintainer': 'Nexus Incorporation Pvt. Ltd.',
    'depends': [
        'base',
        'crm',
        'product',
        'product_brand'
        # 'contact',
        ],
    'data': [
        #views
            'views/res_partner_inherit_view.xml',
            'views/crm_lead_inherit_view.xml',
            
        #security
            'security/ir.model.access.csv',
        ],
    'application': True,

    'license': 'OPL-1',
}
