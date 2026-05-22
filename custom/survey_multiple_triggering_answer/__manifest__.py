# -*- coding: utf-8 -*-
{
    'name': "Survey Conditional Questions Enhancement",
    'version': '1.0',
    'summary': "Enhances survey questions with Many2many conditional triggers.",
    'description': """
        This module updates the survey application by changing the triggering answer field 
        from Many2one to Many2many, allowing multiple answers to trigger conditional questions.
    """,
    'author': "Nexus Incorporation Pvt. Ltd.",
    'website': "https://nexusgurus.com",
    'category': 'Surveys',
    'license': 'LGPL-3',
    'depends': ['survey'],
    'data': [
        'views/survey_question_views.xml',
        'views/survey_question_template.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'maintainers': ['Bipin Shrestha'],
}
