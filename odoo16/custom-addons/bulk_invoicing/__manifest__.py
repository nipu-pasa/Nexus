{
    'name': 'EduInvoice',
    'version': '15.0',
    'summary': 'Student Management and Bulk Invoicing Solution',
    'category': 'Invoicing',
    'depends': ['account'],
    "author": "Nexus Incorporation Pvt. Ltd.",
    'description': '''
        EduInvoice is a comprehensive solution for managing student information and
        handling bulk invoicing in educational institutions. It provides powerful
        features to streamline student management processes and automate the
        invoicing of fees.

        Key Features:
        - Student profile management with detailed information such as ID, intake,
          course, level, and more.
        - Tracking student progress, including academic achievements and promotions.
        - Bulk invoicing functionality for generating and sending invoices to multiple
          students simultaneously.
        - Integration with accounting systems for seamless financial management.
        - Customizable reports and analytics to gain insights into student data and
          financial performance.

        EduInvoice simplifies student administration and invoicing, enabling educational
        institutions to efficiently manage their operations and ensure accurate
        financial transactions.

        This module requires the following dependencies:
        - Base module

        For more information, please refer to the module documentation.
    ''',
    'data': [
        'security/ir.model.access.csv',
        'data/student_tag_data.xml',
        'views/bulk_invoice_view.xml',
        'views/invoice_filter_customize.xml',
        'views/student_kanban_view.xml',
        'views/invoice_tree_customize.xml',
        'views/progression_log_button.xml',
        'Wizard/bulk_invoice_wizard.xml',

    ],

    'license': 'AGPL-3',
    'installable': True,
    'application': True,
    'auto_install': False,
}
