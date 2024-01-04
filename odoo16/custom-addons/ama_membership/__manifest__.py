# -*- coding: utf-8 -*-
{
    'name': 'AMA Membership',
    'version': '16.0.0.0',
    'sequence': 115,
    'summary': 'Basic fields for AMA membership',
    'description': """Basic fields for AMA membership""",
    'author': '10 Orbits pvt. ltd.',
    'data':[
        'security/ir.model.access.csv',
        'data/res.country.csv',
        'data/country.nationality.csv',
        'data/member_number_configuration.xml',
        'views/configurations.xml',
        'views/membership.xml',
        'wizards/household_wizard.xml',
        'views/res_partner.xml',
        'views/household_position.xml',
        'views/country_calling_code.xml',
        'views/member_number_configuration.xml',
        'views/country_nationality.xml',
        'views/res_country.xml',
        'views/household.xml',
    ],
    'depends': [
        'membership','contacts','purchase','purchase_stock','sale_subscription','phone_validation'
    ],
    'application': True,
    'external_dependencies': {'python': ['validate_email']},
}
