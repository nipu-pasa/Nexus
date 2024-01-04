# -*- coding: utf-8 -*-


from odoo import models,fields,_
import logging
_logger = logging.getLogger(__name__)

class kraTemplatejobwizard(models.TransientModel):
    _name = 'kra.template.wiz.job'
    _description = 'KRA Template Wizard'

    department_employee_ids = fields.Many2many('hr.employee',string="Department Employees")
    
    def create_bulk_appraisal_position(self):
        for emp in self.department_employee_ids:

            template_id = self.env['kra.template'].search([('job_id', '=', emp.job_id.id), ('department_id', '=', emp.department_id.id),('evaluation_type', '=', 'position'),('is_active', '=', True)])
            reviewer_plan = template_id.reviewer_plan
            if template_id:
                kra_template_id = template_id
                kra_eval = self.env['kra.evaluation'].search([('employee_id','=',emp.id)])
                if not kra_eval:
                    kra = self.env['kra.evaluation'].create(
                    {
                        'employee_id': emp.id,
                        'reviewer_plan': reviewer_plan,
                        'kra_template_id': kra_template_id.id
                    })
                    kra._change_kra_template()
                else:
                    if kra_eval.state == 'done' and kra_eval.reviewer_plan == reviewer_plan:
                        other_kra = self.env['kra.evaluation'].create(
                        {
                            'employee_id': emp.id,
                            'reviewer_plan': reviewer_plan,
                            'kra_template_id': kra_template_id.id
                        })
                        other_kra._change_kra_template()
                    elif kra_eval.state == 'submit' and kra_eval.reviewer_plan != reviewer_plan:
                            other_kra2 = self.env['kra.evaluation'].create(
                            {
                                'employee_id': emp.id,
                                'reviewer_plan': reviewer_plan,
                                'kra_template_id': kra_template_id
                            })
                            other_kra2._change_kra_template()  


        return {
            'name': _("KRA Evaluation"),
            'type': 'ir.actions.act_window',
            'view_mode': 'tree,form',
            'res_model': 'kra.evaluation',
            'type': 'ir.actions.act_window',
        }


