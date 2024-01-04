{
    'name': 'Branch Customization',
    'version': '16.0.0.3',
    'category': 'Sales',
    'summary': 'Default branch on form view and record rule has been added.',
    "description": """
    """,
    'author': 'Nexus Incorporation Pvt. Ltd.',
    'depends': ['branch'],
    'data': [
        'security/ir.model.access.csv',
        'security/branch_security.xml',
    ],
    'license' : 'OPL-1',
    'installable': True,
    'auto_install': False,
}
