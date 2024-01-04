# -*- coding: utf-8 -*-
{
    'name': "Stock Summary Report",
    'version': '16.0.1.0',
    'summary': """
        Get the Overall Stock Summary with Transaction Between Two Dates.""",
    'description': """
        Get the Overall Stock Summary with Transaction Between Two Dates.
    """,
    'author': "10 Orbits",
    'website': "https://www.10orbits.com/",
    'maintainer': "Dipak Kumar Thakur",
    'category': 'Warehouse',
    'depends': ['base','report_xlsx','stock'],
    'external_dependencies': {'python': ['nepali_datetime']},
    'data': [
        'security/ir.model.access.csv',
        'wizard/stock_summary.xml'
    ],
}