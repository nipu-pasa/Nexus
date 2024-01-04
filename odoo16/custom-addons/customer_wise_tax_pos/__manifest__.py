# -*- coding: utf-8 -*-
{
    'name': 'Customer Wise Tax POS',
    'version': '16.0.0.1.0',
    'category': 'Point of Sale"',
    'sequence': 120,
    'summary': 'Partner Wise Tax POS',
    'description': """""",
    'author': '10Orbits Pvt Ltd., Dipak Kumar Thakur',
    'data': [
        'views/res_partner.xml',
        'views/pos_customer_tax.xml',
        'views/filter_account_tax.xml',
        'views/pos_order.xml',
        # 'views/res_branch.xml',
        'views/pos_config.xml',
    ],
    'depends': ['base','point_of_sale','account','branch','membership'],
    'application': True,
    'assets': {
        'point_of_sale.assets': [
        "customer_wise_tax_pos/static/src/js/custom_partner_tax.js",
        "customer_wise_tax_pos/static/src/xml/OrderSummaryInherit.xml",
        ],
    }
}