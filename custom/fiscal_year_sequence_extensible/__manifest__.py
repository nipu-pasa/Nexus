# -*- coding: utf-8 -*-
{
    'name': "Fiscal Year Sequence Extensible",
    'summary': """
        Fiscal Year Sequence Extensible""",
    'description': """
        Fiscal year sequence extensible module is to add prefix and suffix from date range of sequence. We can use %(prefix)s and %('suffix')s as prefix and suffix code.
    """,
    "author": "PPTS [India] Pvt.Ltd.",
    "website": "http://www.pptssolutions.com",
    "complexity": "easy",
    'license': 'LGPL-3',
    'support': 'business@pptservices.com',
    'category': 'Account',
    'version': '18.0.0.1',
    'depends': ['base','od_journal_sequence'],
    'data': [
        'security/base_groups.xml',
        'security/ir.model.access.csv',
        'views/ir_sequence_view.xml',
    ],
    'images': ['static/description/banner.png'],
    'installable': True,
    'application': True,
}
