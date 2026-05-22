# -*- coding: utf-8 -*-

{
    'name': 'ZK TECO Attendance Integration',
    'version': '1.0.0.0',
    'category': 'Human Resources',
    'summary': 'Integrate ZK TECO Devices for Employee Attendances',
    'description': """
        This module integrates ZK TECO attendance devices with Odoo's HR module, allowing seamless tracking and management of employee attendance.

        Features:
        - Fetch attendance data from ZK TECO machines using the pyzk library (version 1.9).
        - Add attendance records to Odoo's attendance system.
        - Generate detailed attendance reports based on various criteria.

        Note: Ensure that the pyzk library (version 1.9) is installed and configured properly for this integration to work correctly.
    """,
    'website': 'https://nexusgurus.com',
    'author': 'Nexus Incorporation Pvt. Ltd',
    'maintainer': 'Nipesh Maharjan',
    'license': 'AGPL-3',
    'depends': ['hr', 'hr_attendance', 'report_xlsx', 'hr_holidays'],
    'data': [
        'security/pyzk_security.xml',
        'security/ir.model.access.csv',
        'views/device_users_view.xml',
        'views/devices_view.xml',
        'views/device_attendances_view.xml',
        'views/combined_attendances_view.xml',
        'reports/attendance_reports.xml',
        'wizard/user_wizard.xml',
        'wizard/report_wizard.xml',
    ],
    'installable': True,
    'auto_install': False,
    'application': True,
    'external_dependencies': {
        'python': ['pyzk'],
    },
}
