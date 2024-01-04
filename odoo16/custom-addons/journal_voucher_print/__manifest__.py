# -*- coding: utf-8 -*-
{
    'name': "Journal Voucher Report",
    'summary': """ Report To Print Journal Voucher""",
    'description': """
        Created a report format to print journal voucher.
    """,
    'author': "Nexus Incorporation Pvt. Ltd.",
    'website': "https://www.nexusgurus.com",
    'version': '0.27',
    'maintainer': 'Nexus Incorporation Pvt. Ltd.',
    'depends': [
            'account',
        ],
    'data': [
            'report/report_view.xml',
           'report/journal_voucher_report.xml',
           
        ],
    'application': True,

    'license': 'OPL-1',
}