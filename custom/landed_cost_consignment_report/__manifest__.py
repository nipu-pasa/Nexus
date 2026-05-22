# -*- coding: utf-8 -*-
{
    'name': 'Landed Cost Consignment Report',
    'version': '18.0.0.1',
    'category': 'Accounts',
    'summary': ''' Landed Cost Consignment Report''',
    'author': 'Nexus Incorporation Pvt Ltd.',
    'license': "OPL-1",
    'maintainer':'Nipesh Maharjan',
    'depends': [
        'base',
        'account',
        'purchase',
        'stock_landed_costs','product','ird_feature'
    ],
    'data': [
        'security/ir.model.access.csv',
        'wizard/landed_cost_report_view.xml',
        'wizard/landed_cost_report_pivot_view.xml',
        'wizard/landed_cost_report_pivot_view_detail.xml',
        
    ],
    'demo': [],  
    'auto_install': False,
    'installable': True,
    'application': True
}
