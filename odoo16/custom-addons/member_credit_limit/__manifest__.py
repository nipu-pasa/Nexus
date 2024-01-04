# -*- coding: utf-8 -*-
{
    'name': 'Member Credit Limit',
    'version': '16.0.0.1.0',
    'category': 'CRM/Member',
    'sequence': 117,
    'summary': 'Manage Customer Credit Limit',
    'description': """""",
    'author': '10Orbits Pvt Ltd, Dipak Kumar Thakur',
    'data': [
        'security/group.xml',
        'views/res_partner.xml',
    ],
    'depends': ['base','point_of_sale','sale','account','sale_management','ama_membership'],
    'application': True,
    'assets': {
        'point_of_sale.assets': [
        "member_credit_limit/static/src/js/pos_inherit.js",
        # "member_credit_limit/static/src/js/PartnerWidget.js",
        ],
    }
}