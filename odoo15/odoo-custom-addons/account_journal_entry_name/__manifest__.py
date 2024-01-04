# -*- coding: utf-8 -*-
{
    'name': "Account Jounal Entry Name",
    'summary': """ Add Journal Entry Name""",
    'description': """
        Journal Entry Number Should Be As Same Of The Payment Name
    """,
    'author': "Nexus Incorporation Pvt. Ltd.",
    'website': "https://www.nexusgurus.com",
    'version': '0.27',
    'maintainer': 'Nexus Incorporation Pvt. Ltd.',
    'depends': [
        'account',
        ],
    'data': [
        #views
            'views/account_move.xml',
        ],
    'application': True,

    'license': 'OPL-1',
}