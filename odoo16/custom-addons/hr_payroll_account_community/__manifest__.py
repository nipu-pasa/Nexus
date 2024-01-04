# -*- coding: utf-8 -*-

{
    'name': 'Odoo16 Payroll Accounting',
    'category': 'Generic Modules/Human Resources',
    'summary': """
          Generic Payroll system Integrated with Accounting,Expense Encoding,Payment Encoding,Company Contribution Management
    """,
    'description': """Odoo16 Payroll Accounting,Odoo16 Payroll,Odoo 16,Payroll Accounting,Accounting""",
    'version': '16.0.1.0.1',
    'author': 'Odoo SA,Cybrosys Techno Solutions',
    'company': 'Cybrosys Techno Solutions',
    'maintainer': 'Cybrosys Techno Solutions',
    'website': 'https://www.cybrosys.com',
    'depends': ['hr_payroll_community', 'account'],
    'data': ['security/ir.model.access.csv', 'views/hr_payroll_account_views.xml'],
    'license': 'AGPL-3',
}
