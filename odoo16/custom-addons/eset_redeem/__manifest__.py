# -*- coding: utf-8 -*-
{
    'name': "ESET Redeem",
    'summary': """
        Redeem ESET Activation code from Gift Card.""",
    'description': """
         Redeem ESET Activation code from Gift Card.
    """,
    'author': "Nexus Incorporation Pvt. Ltd.",
    'maintainer': "Bipin Shrestha",
    'website': "http://nexusgurus.com",
    'category': 'Website',
    'version': '16.0.0.1',
    'depends': ['base_address_extended', 'website', 'mail', 'contacts', 'stock', 'portal'],
    'data': [
        'security/ir.model.access.csv',
        'wizards/decrypt_wizard_view.xml',
        'wizards/cancel_key.xml',
        'data/email_template.xml',
        'data/subscription_template.xml',
        'data/otp_template.xml',
        'data/activation_key_template.xml',
        'data/validation_template.xml',
        'data/portal.xml',
        'views/subscription_details.xml',
        'views/master_licenses.xml',
        'views/activation_key_details.xml',
        'views/menu_items.xml',
        'views/website_menu.xml'
    ],
    "assets":
        {
        'web.assets_frontend':
        [
            'eset_redeem/static/src/css/style.css',
            'eset_redeem/static/src/js/otp_valid.js',
            'eset_redeem/static/src/js/custom.js',
        ],
    },
    'installable': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
