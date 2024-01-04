# -*- coding: utf-8 -*-
{
    'name': 'AMA Membership Type',
    'version': '16.0.0.0',
    'sequence': 115,
    'summary': 'Basic fields for AMA membership type',
    'description': """Basic fields for AMA membership type""",
    'author': 'Nexus Incorporation Pvt. Ltd.',
    'data':[
        'security/ir.model.access.csv',
        'views/res_partner.xml',
        'views/account_account.xml',
    ],
    'depends': [
        'base','contacts', 'ama_membership','point_of_sale','sale'
    ],
    'assets': {
        'point_of_sale.assets': [
            'ama_membership_type/static/src/xml/pos_session.xml',
            'ama_membership_type/static/src/xml/pos_partner_list.xml',
            'ama_membership_type/static/src/js/db.js',
        ],
    },
    'application': True,
}
