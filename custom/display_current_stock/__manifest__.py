{
    'name': 'Stock Display in Purchase and Sales Order Lines',
    'version': '18.0.1.0.0',
    'summary': 'Display current stock on PO and SO lines based on internal locations',
    'category': 'Inventory',
    'author': "Nexus Incorporation Pvt. Ltd.",
    'website': "https://www.nexusgurus.com",
    'depends': ['stock', 'purchase', 'sale'],
    'data': [
        'views/stock_location_view.xml',
        'views/purchase_order_view.xml',
        'views/sale_order_view.xml',
    ],
    'installable': True,
    'application': False,
}