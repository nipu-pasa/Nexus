# -*- coding: utf-8 -*-
{
    'name': "Employee Details API Integration",
    'summary': "Integrate an API to retrieve employee details.",
    'description': "This module integrates an API for retrieving detailed information about employees from the HR system. It provides endpoints to fetch employee details with optional filtering and sorting parameters.",
    'author': "Nexus Incorporation Pvt. Ltd.",
    'maintainer': "Nipesh Maharjan",
    'website': "http://nexusgurus.com",
    'depends': ['hr'],
    'data': [
        'security/ir.model.access.csv',
        'views/api_key_views.xml'
    ],
    'version': '15.0.1.0',
    'license': 'Other proprietary',
    'category': 'Tools',
    'auto_install': False,
    'installable': True,
    'application': False,
    'images': [
        'static/description/icon.png',
    ],
    'external_dependencies': {
        'python': [
        ],
    },
    'demo': [],
    'tests': [],
    'external_links': [],
}
