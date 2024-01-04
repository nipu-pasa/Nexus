# -*- coding: utf-8 -*-
{
    'name': "Generate ID Based On Joining Date Of Employee",
    'summary': """ Generate ID Based On Joining Date Of Employee""",
    'description': """
        Generate ID Based On Joining Date Of Employee
    """,
    'author': "NEXUS",
    'website': "https://www.nexus.com",
    'version': '0.27',
    'depends': [
        'base',
        'hr',
        'hr_employee_updation',
        ],
    'data': [

            'data/sequence_identification.xml',
        #views
            'views/employee_view_inherit_form.xml',
        ],
    'demo': [
    ],
    'application': True,

    'license': 'OPL-1',
}