# -*- coding: utf-8 -*-
{
    'name': "Automatic Leave Allocation",
    'summary': """
        Allocate Leave automatically to employees.
       """,
    'description': """
        Automatic allocation of accumulated leave to next year.
    """,
    'version': '16.0.1.0.0',
    'license': "AGPL-3",
    'author': "Nexus Incorporation Pvt. Ltd.",
    'website': "http://nexusgurus.com",
    'maintainer': "Bipin Shrestha",
    'category': 'Human Resources',
    'depends': [
        'hr_holidays', 'hr'
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/hr_holidays_data.xml',
        'data/ir_cron_data.xml',
        'views/config_view.xml',
        'views/hr_leave_time_off.xml'
    ],
    'installable': True,
    'auto_install': False,
    'application': False
}
