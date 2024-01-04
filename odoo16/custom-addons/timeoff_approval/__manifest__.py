# -*- coding: utf-8 -*-
{
    'name': "Leave Approval System",
    'version': '16.0.0.1',
    'summary': """
        Multi Leave Approval System""",
    'description': """
       Multi approval of Time off : 
       1st Approval to Immediate Supervisor 
       2nd Approval to Operation Manager
       3rd Approval to HR Manager
    """,
    'author': "Nexus Incorporation Pvt. Ltd.",
    'maintainer': "Bipin Shrestha",
    'website': "http://nexusgurus.com",
    'category': 'Human Resources',
    
    'depends': ['hr_holidays'],
    'data': [
        'data/mail_data.xml',
        'views/hr_leave.xml',
        'views/hr_employee.xml'
    ],
    'license': 'OPL-1',
    'auto_install': False,
    'installable': True,
    'application': False,
}
