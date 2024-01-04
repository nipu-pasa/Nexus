{
    'name': 'HR Payroll Dashboard and Management',
    'version': '16.0.1.0',
    'author': 'Nexus Incorporation Pvt. Ltd.',
    'maintainer': 'Bipin Shrestha',
    'website': 'https://nexusgurus.com',
    'category': 'Human Resources',
    'summary': """View, edit and compare all your company payslips in a page""",
    'data': [
        'security/ir.model.access.csv',
        'reports/hr_payroll_report.xml',
        'wizards/salary_update.xml',
        'views/hr_payslip.xml',
        'views/hr_tax_line.xml',
        'views/hr_contract.xml',
    ],
    'images': [
        'static/description/icon.jpg',
    ],
    'depends': ['base', 'web', 'hr', 'hr_payroll_community', 'hr_holidays', 'nexus_advance_salary', 'nexus_hr_overtime'],
    'assets': {
        'web.assets_backend': {
            '/payslip_review/static/src/js/payslip_review.js',
            '/payslip_review/static/src/css/payslip_review.css',
            '/payslip_review/static/src/xml/payslip_review.xml',
        },
    },
    'installable': True,
    'auto_install': False,
    'application': False,
    'license': 'GPL-3',
}
