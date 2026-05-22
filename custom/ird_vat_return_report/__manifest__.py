# -*- coding: utf-8 -*-
{
    'name': 'IRD Vat Return Report',
    'version': '18.0.0.1',
    'category': 'Accounts',
    'summary': '''IRD compliance Vat Return Report Extension''',
    'author': 'Nexus Incorporation Pvt. Ltd.',
    'license': "OPL-1",
    'depends': [
        'account',
        'ird_feature',
        'report_xlsx',
    ],
    'external_dependencies': {'python': ['nepali_datetime']},
    'data': [
        'security/ir.model.access.csv',
        'data/ird_report_types_data.xml',
        'views/ird_report_types.xml',
        'wizard/ird_sales_purchase_report_ext_wizard.xml',
        'views/account_move_inherited.xml',
    ],
    'demo': [],
    'auto_install': False,
    'installable': True,
    'application': True
} # type: ignore
