{
    'name': 'POS Config Branch',
    'version': '16.0.0.3',
    'category': 'Point of Sale',
    'summary': 'Default branch on POS Config form view and record rule has been added.',
    "description": """
    """,
    'author': 'Nexus Incorporation Pvt. Ltd.',
    'depends': ['bi_branch_pos'],
    'data': [
        'security/ir.model.access.csv',
        'security/branch_security.xml',
    ],
    'license' : 'OPL-1',
    'installable': True,
    'auto_install': False,
}
