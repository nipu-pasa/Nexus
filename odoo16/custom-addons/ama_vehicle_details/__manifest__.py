# -*- coding: utf-8 -*-
{
    'name': 'AMA Vechile Membership',
    'version': '16.0.0.0',
    'sequence': 115,
    'summary': 'Basic fields for AMA membership',
    'description': """Basic fields for AMA membership""",
    'author': 'Nexus Incorporation Pvt. Ltd.',
    'data':[
        'security/ir.model.access.csv',
        'wizards/household_wizard.xml',
        'views/res_partner.xml',
        'views/household.xml',
    ],
    'depends': [
        'membership','contacts', 'ama_membership'
        ],
    'application': True,
}
