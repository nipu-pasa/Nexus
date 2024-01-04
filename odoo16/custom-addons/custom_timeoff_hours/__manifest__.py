# -*- coding: utf-8 -*-
{
    'name': "Custom TimeOff Hours",

    'summary': """
        Custom TimeOff Hours""",

    'description': """
        Custom TimeOff Hours
    """,
    'author': "Nexus Incoporation Pvt. Ltd.",
    'website': "http://nexusgurus.com",
    'category': 'Human Resources',
    'version': '0.1',
    'depends': ['hr','hr_holidays'],
    'data': [
        'views/hr_leave.xml',        
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
