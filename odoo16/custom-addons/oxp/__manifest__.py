# -*- coding: utf-8 -*-
{
    'name': "OXP Demo App",

    'summary': """
        Demo App for GED Talk
    """,

    'description': """
        Demo App for GED Talk
    """,

    'author': "GED",
    'website': "https://www.odoo.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Tutorial',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['point_of_sale'],
    'application': True,
    'installable': True,
    'data': [
        'views/templates.xml',
    ],
    'assets': {
        'point_of_sale.assets': [
            'oxp/static/src/js/sample_button.js',
            'oxp/static/src/xml/sample_button.xml',
          
        ],
    },
    'license': 'AGPL-3'
}
