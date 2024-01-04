# -*- coding: utf-8 -*-
{
    "name": "Member Application",
    "version": "16.0.0.0.1",
    "author" : "10Orbits, Dipak Kumar Thakur",
    "sequence":99,
    'website': 'nexusgurus.com',
    "summary": "Manage the applications of members that can be approve or reject",
    "category": "Sales",
    "depends": ['base','membership','ama_membership'],
    'description': """Manage the applications of members that can be approve or reject
        """,
    "data": [
        "security/member_application.xml",
        "security/ir.model.access.csv",
        "views/member_application_view.xml",
        "views/res_partner.xml",
    ],
    'installable': True,
    'auto_install': False,
    'application': True,

}
