# -*- coding: utf-8 -*-
{
    'name': 'Nexus Advance Salary',
    'category': 'HR',
    'summary': 'advance salary with installment features',
    'author': 'Nexus Incorporation Pvt. Ltd.',
    'depends': ['base','account',
                'hr_payroll_community', 'hr',
                'hr_recruitment'],
    'data': [        
        # Advance Salary Request
        'views/advance_salary_setting_view.xml',
        'views/report.xml',
        'views/hr_adv_salary_req_data.xml',
        'views/hr_adv_salary_req_view.xml',
        'views/hr_employee_view.xml',
        # 'views/account_move_view.xml',
        'views/reject_reason_view.xml',
        'views/advance_salary_req_template.xml',
        'views/disburse_amt_wiz_view.xml',
        'views/summary_wiz_view.xml',
        'views/template_summary_wiz.xml',
        'security/security_view.xml',
        'security/ir.model.access.csv',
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
