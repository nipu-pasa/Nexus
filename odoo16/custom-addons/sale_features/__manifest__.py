{
    'name': "Sale Features",
    'version': '16.0.0.0.1',
    'sequence': 1,
    'application': True,
    'depends': ['sale', 'account', 'sale_discount_total'],
    'author': "NexusGurus",
    'maintainer':"Dipak Kumar Thakur",
    'company': "Ten Orbits Pvt. Ltd.",
    'website': "https://erp.10orbits.com",
    'category': 'Sales',
    'summary': """
    	Features for sales.
    """,
    'description': """
    	\n - Add an adress field in Sale Form for easy location
        \n - Add an adress field in Account Invoice for easy location
    """,
    'data': [
        'views/sale_order.xml',
        'views/account_invoice.xml',
    ],
}
