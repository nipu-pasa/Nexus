# -*- coding: utf-8 -*-
{
    'name': "CRM Sales Follow Up",
    'summary': """ Follow Ups of CRM Sales""",
    'description': """
        Customization of Customer Relationship Management
    """,
    'author': "Nexus Incorporation Pvt. Ltd.",
    'website': "https://www.nexusgurus.com",
    'version': '0.27',
    'maintainer': 'Nexus Incorporation Pvt. Ltd.',
    'depends': [
        'mail','crm',
        # 'contact',
        ],
    'data': [
            'data/ir_corn.xml',
            'data/start_day_mail_template_data.xml',
            'data/end_day_mail_template_data.xml',
        #views
            'views/crm_lead_inherit_view.xml',

        #security
            'security/ir.model.access.csv',
        ],
    'application': True,

    'license': 'OPL-1',
}
