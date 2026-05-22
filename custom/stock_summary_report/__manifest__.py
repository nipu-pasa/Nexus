# -*- coding: utf-8 -*-
{
    'name': "Stock Summary Report",
    'version': '18.0.1.0',
    'summary': """
        Get the Overall Stock Summary with Stock Transaction Between Two Dates.""",
    'description': """
        Get the Overall Stock Summary with Stock Transaction Between Two Dates.
    """,
    'author': "Nexus Incorporation",
    'website': "www.nexusgurs.com",
    'maintainer': "Nipesh Maharjan",
    'category': 'Warehouse',
    'depends': ['base','report_xlsx','stock','stock_account','account','stock_report_date'],
    'external_dependencies': {'python': ['nepali_datetime']},
    'data': [
        'security/ir.model.access.csv',
        'wizard/stock_summary.xml'
    ],
    'license': 'LGPL-3',
}