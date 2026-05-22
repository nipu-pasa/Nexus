{
    'name': 'Dealer Management',
    'version': '18.0.0.1',
    'summary': 'Dealer Management and Dealer related reporting ',
    'description': "Dealer Management and Dealer related reporting ",
    'author': 'Nexus Incorporation Pvt. Ltd.',
    'maintainer': 'Bimarsha',
    'website': 'http://www.nexusgurus.com',
    'license': 'AGPL-3',
  
    'data': [
        "security/ir.model.access.csv",
        "views/dealer_management.xml",
        "views/res_partner.xml",
        "views/sale_order.xml",
        "views/account_move.xml",
    ],

    'depends': ['sale','base','account'],
    'installable': True,
    'application': False,
    'auto_install': False,
}
