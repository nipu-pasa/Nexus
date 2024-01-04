# -*- coding: utf-8 -*-
{
    'name': 'Subscription Customization',
    'version': '16.0.0.0',
    'category': 'Sales/Subscriptions',
    'sequence': 116,
    'summary': 'Unit Price According To day rate if subscription done on alter day',
    'description': """""",
    'author': 'Dipak Kumar Thakur',
    'depends': [
        'sale',
        'sale_subscription',
        'sale_management',
        'member_credit_limit',
        'ama_membership',
        'account',
        'sale_management',
        'ama_membership_type',
        'customer_wise_tax_pos'
    ],
    'data': [
        'security/ir.model.access.csv',
        'security/groups.xml',
        'wizards/sale_subscription_hold.xml',
        'views/sale.xml',
        'views/sale_order_template_line.xml',
        'views/account_move.xml',
    ],
    'application': True,
}
