# -*- coding: utf-8 -*-
{
    'name': 'Data Sync API',
    'version': '1.0',
    'category': 'Tools',
    'summary': 'Manage synchronization between system data and external APIs',
    'author': 'Nexus Incorporation Pvt. Ltd.',
    "website": "https://erp.nexusgurus.com",
    'maintainer': 'Bipin Shrestha',
    'description': """
        This module enables seamless synchronization of data between system and external APIs.
        It provides functionalities to configure API connections, define field mappings, and perform data synchronization tasks.
        Please refer to the official documentation for detailed information and usage guidelines.
    """,
    'depends': ['base', 'mail'],
    'data': [
        'security/ir.model.access.csv',
        'views/api_config_view.xml',
        'views/data_sync_view.xml',
        'views/menu_items_view.xml'
    ],
    "images": ["static/description/icon.png"],
    'installable': True,
    'auto_install': False,
    'application': True,
    'license': 'AGPL-3',
}
