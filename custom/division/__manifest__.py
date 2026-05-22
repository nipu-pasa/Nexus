{
    "name":"Division Configurations",
    "version":"18.0.0.1",
    "summary":"Ability to create divisions, assign users to divisions,and link divisions to modules like Sales, Purchase, Inventory, Accounting, and Reporting, ensuring proper access control and alignment with organizational structure",
    "descrpiton":"Ability to create divisions, assign users to divisions,and link divisions to modules like Sales, Purchase, Inventory, Accounting, and Reporting, ensuring proper access control and alignment with organizational structure",
    "author":"Nipesh Maharjan",
    'depends': ['base','account','sale'],
    "installable": True,
    "auto_install": False,
    "license" : 'LGPL-3',
    "data":[
        'security/ir.model.access.csv',

        #reports
        'report/account_invoice_report.xml',

        #views
        'views/division.xml',
        'views/res_users.xml',
        'views/account_move.xml',
        'views/account_journal.xml',
        'views/sale_order.xml',
        'views/stock_picking.xml',
        'views/stock_move.xml',
        'views/stock_move_line.xml',
        'views/product_template.xml',
        # 'views/stock_valuation_layer.xml',
        'wizards/account_payment.xml',
        
    ],

}