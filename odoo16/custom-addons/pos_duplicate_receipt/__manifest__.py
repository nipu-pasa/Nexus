# -*- coding: utf-8 -*-
# This module open source
# Design and development by: TL Technology (thanhchatvn@gmail.com)
{
    'name': "POS Duplicate Receipt",
    'version': '1.0.0',
    'category': 'Point of Sale',
    'author': 'TL Technology',
    'live_test_url': 'http://posodoo.com/web/signup',
    'price': '0',
    'website': 'http://posodoo.com',
    'sequence': 0,
    'depends': [
        'point_of_sale'
    ],
    'demo': [
        'demo/demo_data.xml',
    ],
    'data': [
        'security/ir.model.access.csv',
        # 'data/parameter_data.xml',
        # 'template/import_library.xml',
        # 'views/pos_config.xml',
        # 'views/ReceiptScreen.xml',
    ],
    # 'qweb': [
    #     'static/src/xml/*.xml'
    # ],
    "currency": 'EUR',
    "external_dependencies": {
        "python": [],
        "bin": []
    },
    'images': ['static/description/icon.png'],
    'support': 'thanhchatvn@gmail.com',
    "license": "OPL-1",
    'installable': True,
    'application': True,
    'assets': {
        'point_of_sale.assets': [
        # "pos_duplicate_receipt/static/src/js/pos_dup_receipt.js",
        "pos_duplicate_receipt/static/src/xml/ReceiptScreen_copy.xml",
        ],
    }
}
