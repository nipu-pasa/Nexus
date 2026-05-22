# -*- coding: utf-8 -*-
{
    'name': 'Khalti Payment Provider',
    'category': 'Accounting',
    'summary': 'Payment Provider: Khalti Implementation',
    'version': '1.0',
    'author': 'Nexus Incorporation',
    'description': """Khalti Payment Provider""",
    'depends': ['base','web','payment','website', 'sale'],
    'application': True,
    'data': [
        'views/payment_aquirer_views.xml',
        'views/payment_khalti_templates.xml',
        'data/payment_acquirer_data.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'payment_khalti/static/src/js/payment_form.js',
        ],
    },
    'uninstall_hook': 'uninstall_hook',
    'post_init_hook': 'post_init_hook',
}
