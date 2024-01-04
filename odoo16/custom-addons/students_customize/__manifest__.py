# -*- coding: utf-8 -*-
{
    'name': "Student Customize",
    'summary': """ Customization of kanban view of Student""",
    'description': """
        Customization of  kanbanview
    """,
    'author': "sagar",
    'website': "https://www.sagar.com",
    'version': '0.27',
    'depends': [
        'base',
        'bulk_invoicing',
        
        ],
    'data': [
        #views
        'views/kanban.xml',
        'views/invoice.xml',
        'views/invoice_filter.xml',
        'views/button.xml',
        
       
        ],
    'demo': [
    ],
    'application': True,

    'license': 'OPL-1',
}
