{
    'name': 'Sale Product Packaging',
    'version': '18.0.0.1',
    'category': 'Sales',
    'summary': 'Add packaging support to Sale Orders',
    'description': 'This module extends the Sales app to support product packaging.',
    'depends': ['sale','sale_stock'],
    'author': "Nexus Incorporation Pvt. Ltd.",
    'website': "https://www.nexusgurus.com",
    'license': 'LGPL-3',
    'application': False,
    'installable': True,
    'auto_install': False,
    'assets': {
        'web.assets_backend': [
            'sale_product_packaging/static/src/js/**/*',
        ],
    },
    'data':[
        "views/sale_order.xml",
    ],
}
