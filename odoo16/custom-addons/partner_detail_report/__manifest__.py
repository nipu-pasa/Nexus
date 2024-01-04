
# -*- coding: utf-8 -*-
{
    'name': 'Partner Detailed Report',
    'version': '16.0.1.0.1',
    'summary': """Partner Detailed Report""",
    'description': """Partner Detailed Report""",
    'category': 'Accounting',
    'author': 'Nexus Incorporation Pvt. Ltd.',
    'company': 'Nexus Incorporation Pvt. Ltd.',
    'maintainer': 'Nexus Incorporation Pvt. Ltd.',
    'depends': ['base', 'account', 'report_xlsx', 'web'],
    'website': 'https://nexusgurus.com',
    'data': [
        'security/ir.model.access.csv',
        # 'wizard/rep_account_account.xml',
        'wizard/xlsx_partner_rep.xml',
        'reports/day_book_report.xml',
        'reports/partner_detail_template.xml',
        'views/res_partner.xml'
    ],
    'qweb': [],
    'images': ['static/description/banner.jpg'],
    'license': 'OPL-1',
    'installable': True,
    'auto_install': False,
    'application': False,
}
