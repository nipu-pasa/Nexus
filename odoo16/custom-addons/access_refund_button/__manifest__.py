# -*- coding: utf-8 -*-
# Part of BrowseInfo. See LICENSE file for full copyright and licensing details.

{
    "name" : "Refund Button Access",
    "version" : "16.0.0.3",
    "category" : "Point of Sale",
    'summary': 'Refund Button Access to the selected User',
    "description": """
    """,
    "author": "NEXUS Incorporation",
    "website" : "https://www.nexusgurus.com",
   
    "depends" : ['point_of_sale','pos_all_in_one'],
    "data": [
        'views/customize_pos_disable_view.xml',
    ],

    "auto_install": False,
    'license': 'OPL-1',
    "installable": True,
    'assets': {
        'point_of_sale.assets': [
            'access_refund_button/static/src/xml/pos_disable.xml',
        ],
    },
}
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
