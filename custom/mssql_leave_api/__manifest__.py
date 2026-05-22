{
    'name': 'MSSQL Leave API',
    'version': '1.0',
    'category': 'Human Resources',
    'summary': 'Manage and import leave records from MSSQL devices into Odoo.',
    'description': """
        This module integrates with MSSQL-based devices to import and manage leave records.
        Features:
        - Multi-device support with individual configurations
        - Dynamic user mapping between devices and Odoo
        - Configurable import and processing of leave data
        - Customizable views and reports
        - Enhanced security and access control
    """,
    'author': 'Nexus Incorporation Pvt. Ltd.',
    'depends': ['base', 'hr', 'hr_holidays'],
    'data': [
        'security/ir.model.access.csv',
        'views/leave_api_configuration_views.xml',
        'views/menu_items.xml',
    ],
    'installable': True,
    'application': True,
}
