# -*- coding: utf-8 -*-
{
    'name': 'Performance Evaluation Rating',
    'category': 'HR',
    'summary': 'Performance Appraisal and Rating',
    'author': 'Nexus Incorporation Pvt Ltd',
    'depends': ['base', 'hr_payroll_community', 'hr',],
    'data': [        
        'security/security.xml',
        'security/ir.model.access.csv',
        'views/kra_template.xml',
        'views/kra_evaluation.xml',
        'wizard/kra_wizard.xml',
        'report/report.xml',
        'report/kra_evaluation_report.xml',
        'report/kra_analysis_report.xml',

    ],
    'external_dependencies': {
        'python': [
            'numpy'
        ],
    },
    'installable': True,
    'auto_install': False,
}

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
