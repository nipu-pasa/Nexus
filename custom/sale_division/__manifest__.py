{
    "name":"Sale Division",
    "version":"18.0.0.1",
    "summary":"Ability to create divisions, assign users to divisions,and link divisions to modules like Sales, Purchase, Inventory, Accounting, and Reporting, ensuring proper access control and alignment with organizational structure",
    "descrpiton":"Ability to create divisions, assign users to divisions,and link divisions to modules like Sales, Purchase, Inventory, Accounting, and Reporting, ensuring proper access control and alignment with organizational structure",
    "author":"Bimarsha Raj Devkota",
    'depends': ['sale','division','sale_stock'],
    "installable": True,
    "auto_install": False,
    "license" : 'LGPL-3',
    "data":[
        'views/account_move.xml',
        'views/sale_order_line.xml',
        # 'views/sale_order.xml',
        'views/stock_picking.xml',
    ],

}
