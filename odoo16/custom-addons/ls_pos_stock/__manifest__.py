# -*- coding: utf-8 -*-

{
    'name': 'POS Stock',
    'category': 'Point of Sale',
    'summary': 'Hide out of stock products.',
    'version': '16.0',
    'license': 'LGPL-3',
    'author': "Linescripts Softwares",
    'support': 'support@linescripts.com',
    'website': "https://www.linescripts.com",
    'description':
    """
    Hide out of stock products.
    """,
    'depends': ['point_of_sale'],
    'data': [
        'views/pos_options.xml',
    ],
    'images': ['static/description/images/pos_stock_2.jpg'],
    'assets': {
        'point_of_sale.assets': [
            '/ls_pos_stock/static/src/js/ProductsWidget.js',
            '/ls_pos_stock/static/src/xml/pos_stock.xml',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,

}
