# -*- coding: utf-8 -*-
{
    'name': 'POS Customization',
    'version': '16.0.0.1.0',
    'category': 'Point of Sale"',
    'sequence': 121,
    'summary': 'POS Customization',
    'description': """""",
    'author': 'NexusGurus, Dipak Kumar Thakur',
    'data': [
        'views/account_move.xml',
        'views/custom_pos_disable_view.xml',
        'views/pos_config_view.xml',
    ],
    'depends': ['base','point_of_sale','account', 'pos_all_in_one','pos_restaurant','hr'],
    'application': True,
    'assets': {
        'point_of_sale.assets': [
            "pos_customization/static/src/js/Popups/ClosePosPopup_Inherit.js",
            "pos_customization/static/src/js/ProductScreen/ControlButtons/SubmitOrderButtonInherit.js",
            "pos_customization/static/src/xml/Popups/CashOpeningPopupInherit.xml",
            "pos_customization/static/src/xml/pos_disable.xml",
            "pos_customization/static/src/js/ServiceEmployee.js",
            "pos_customization/static/src/xml/ServiceEmployee.xml",
        ],
    }
}