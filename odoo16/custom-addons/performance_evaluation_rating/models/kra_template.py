import datetime
from odoo import models, fields, api, _
from odoo.exceptions import Warning, UserError

import logging
_logger = logging.getLogger(__name__)


class kratemplate(models.Model):
    _name = 'kra.template'
    _inherit = ['mail.thread']
    _description = 'KRA Template'

    name = fields.Char(string="Name", required=True)
    department_id = fields.Many2one('hr.department', string="Department")
    job_id = fields.Many2one('hr.job', string="Job Position")
    job_ids = fields.Many2many('hr.job',string="Job Positions", domain="[('department_id', '=', department_id)]")
    active = fields.Boolean(string='Active', default=True)
    is_active = fields.Boolean(string="Is Active", default=True)
    questions_ids = fields.One2many('kra.question','kr_tmpl_id', string="Factors")
    department_temp_employee_ids = fields.Many2many('hr.employee',string="Employees")
    reviewer_plan = fields.Selection(string="Reviewer Plan", selection=[("Month", "Monthly"),("Three-Month", "Three-Monthly"),("Six-Month", "Six-Monthly"), ("Year", "Yearly")], default='Month')
    employee_id = fields.Many2one('hr.employee', string="Employee")
    evaluation_type = fields.Selection([
        ('employee', 'By Employee'),
        ('company', 'By Company'),
        ('department', 'By Department'),
        ('position', 'By Job Position')],
        string='Mode', required=True, default='company',
        help="Allow to create evaluation in batchs:\n- By Employee: for a specific employee"
             "\n- By Company: all employees of the specified company"
             "\n- By Department: all employees of the specified department"
             "\n- By Job Position: all employees of the specific job position")

    @api.onchange('department_id')
    def _onchange_department(self):
        job_list = []
        job_obj = self.env['hr.job'].search([('department_id', '=', self.department_id.id)])
        if job_obj:
            for lst in job_obj:
                job_list.append(lst.id)
            self.job_ids = [(6,0,job_list)]

    @api.onchange('job_ids')
    def _onchange_job_ids(self):
        employee_list = []
        empjob_obj = self.env['hr.employee'].search([('job_id', 'in', self.job_ids.ids),('active','=',True)])
        if empjob_obj:
            for lst in empjob_obj:
                employee_list.append(lst.id)
            self.department_temp_employee_ids = [(6,0,employee_list)]

    @api.onchange('job_id')
    def _onchange_job_id(self):
        employee_list = []
        empjob_obj = self.env['hr.employee'].search([('job_id', '=', self.job_id.id),('active','=',True)])
        if empjob_obj:
            for lst in empjob_obj:
                employee_list.append(lst.id)
            self.department_temp_employee_ids = [(6,0,employee_list)]

    def action_create_department_appraisal(self):
        if self.is_active == True:

            for emp in self.department_temp_employee_ids:
                flag = 0         
                template_id = self.id
                reviewer_plan = self.reviewer_plan
                if template_id:
                    kra_template_id = template_id
                    kra_eval = self.env['kra.evaluation'].search([('employee_id','=',emp.id), ('reviewer_plan','=',reviewer_plan)])
                    kra_eval_six_monthly = self.env['kra.evaluation'].search([('employee_id','=',emp.id), ('reviewer_plan','=','Six-Month'),('year','=', str(datetime.datetime.now().year))])
                    kra_eval_three_monthly = self.env['kra.evaluation'].search([('employee_id','=',emp.id), ('reviewer_plan','=','Three-Month'),('year','=', str(datetime.datetime.now().year))])
                    if not kra_eval:
                        kra = self.env['kra.evaluation'].create(
                        {
                            'employee_id': emp.id,
                            'reviewer_plan': reviewer_plan,
                            'kra_template_id': kra_template_id
                        })
                        kra._change_kra_template()
                    else:
                        for rec in kra_eval:
                            if rec and rec.state == 'submit' and rec.reviewer_plan == 'Month':
                                flag = 1
                            elif rec and rec.state == 'submit' and rec.year == str(datetime.datetime.now().year) and rec.reviewer_plan != 'Year':
                                flag = 1
                            elif len(kra_eval_six_monthly) >= 2:
                                flag = 1
                            elif len(kra_eval_three_monthly) >= 4:
                                flag = 1
                                
                        if flag == 0:
                            for res in kra_eval:
                                if res  and res.reviewer_plan != 'Month':
                                    other_kra = self.env['kra.evaluation'].create(
                                    {
                                        'employee_id': emp.id,
                                        'reviewer_plan': reviewer_plan,
                                        'kra_template_id': kra_template_id
                                    })
                                    other_kra._change_kra_template()
                                    break 
                                if res and res.state == 'done' and res.reviewer_plan == 'Month':
                                    other_kra = self.env['kra.evaluation'].create(
                                    {
                                        'employee_id': emp.id,
                                        'reviewer_plan': reviewer_plan,
                                        'kra_template_id': kra_template_id
                                    })
                                    other_kra._change_kra_template()
                                    break 

            return {
                'name': _("KRA Evaluation"),
                'type': 'ir.actions.act_window',
                'view_mode': 'tree,form',
                'res_model': 'kra.evaluation',
                'type': 'ir.actions.act_window',
            }
        else:
            raise UserError(_('The Template must be active to create Appraisal!!'))

    def action_create_job_position_appraisal(self):
        if self.is_active == True:
            
            for emp in self.department_temp_employee_ids:
                flag = 0     
                template_id = self.id
                reviewer_plan = self.reviewer_plan
                if template_id:
                    kra_template_id = template_id
                    kra_eval = self.env['kra.evaluation'].search([('employee_id','=',emp.id), ('reviewer_plan','=',reviewer_plan)])
                    kra_eval_six_monthly = self.env['kra.evaluation'].search([('employee_id','=',emp.id), ('reviewer_plan','=','Six-Month'),('year','=', str(datetime.datetime.now().year))])
                    kra_eval_three_monthly = self.env['kra.evaluation'].search([('employee_id','=',emp.id), ('reviewer_plan','=','Three-Month'),('year','=', str(datetime.datetime.now().year))])
                    if not kra_eval:
                        kra = self.env['kra.evaluation'].create(
                        {
                            'employee_id': emp.id,
                            'reviewer_plan': reviewer_plan,
                            'kra_template_id': kra_template_id
                        })
                        kra._change_kra_template()
                    else:
                        for rec in kra_eval:
                            if rec and rec.state == 'submit' and rec.reviewer_plan == 'Month':
                                flag = 1
                            elif rec and rec.state == 'submit' and rec.year == str(datetime.datetime.now().year) and rec.reviewer_plan == 'Year':
                                flag = 1
                            elif len(kra_eval_six_monthly) >= 2:
                                flag = 1
                            elif len(kra_eval_three_monthly) >= 4:
                                flag = 1
                        if flag == 0:
                            for res in kra_eval:
                                if res and res.reviewer_plan != 'Month':
                                    other_kra = self.env['kra.evaluation'].create(
                                    {
                                        'employee_id': emp.id,
                                        'reviewer_plan': reviewer_plan,
                                        'kra_template_id': kra_template_id
                                    })
                                    other_kra._change_kra_template()
                                    break 
                                if res and res.state == 'done' and res.reviewer_plan == 'Month':
                                    other_kra = self.env['kra.evaluation'].create(
                                    {
                                        'employee_id': emp.id,
                                        'reviewer_plan': reviewer_plan,
                                        'kra_template_id': kra_template_id
                                    })
                                    other_kra._change_kra_template()
                                    break
            return {
                'name': _("KRA Evaluation"),
                'type': 'ir.actions.act_window',
                'view_mode': 'tree,form',
                'res_model': 'kra.evaluation',
                'type': 'ir.actions.act_window',
            }
        else:
            raise UserError(_('The Template must be active to create Appraisal!!'))

    def action_create_employee_appraisal(self):
        if self.is_active == True:
            for emp in self.department_temp_employee_ids:
                flag = 0 
                template_id = self.id
                reviewer_plan = self.reviewer_plan
                if template_id:
                    kra_template_id = template_id
                    kra_eval = self.env['kra.evaluation'].search([('employee_id','=',emp.id), ('reviewer_plan','=',reviewer_plan)])
                    kra_eval_six_monthly = self.env['kra.evaluation'].search([('employee_id','=',emp.id), ('reviewer_plan','=','Six-Month'),('year','=', str(datetime.datetime.now().year))])
                    kra_eval_three_monthly = self.env['kra.evaluation'].search([('employee_id','=',emp.id), ('reviewer_plan','=','Three-Month'),('year','=', str(datetime.datetime.now().year))])
                    if not kra_eval:
                        kra = self.env['kra.evaluation'].create(
                        {
                            'employee_id': emp.id,
                            'reviewer_plan': reviewer_plan,
                            'kra_template_id': kra_template_id
                        })
                        kra._change_kra_template()
                    else:
                        for rec in kra_eval:
                            if rec and rec.state == 'submit' and rec.reviewer_plan == 'Month':
                                flag = 1
                            elif rec and rec.state == 'submit' and rec.year == str(datetime.datetime.now().year) and rec.reviewer_plan == 'Year':
                                flag = 1
                            elif len(kra_eval_six_monthly) >= 2:
                                flag = 1
                            elif len(kra_eval_three_monthly) >= 4:
                                flag = 1
                        if flag == 0:
                            for res in kra_eval:
                                if res and res.reviewer_plan != 'Month':
                                    other_kra = self.env['kra.evaluation'].create(
                                    {
                                        'employee_id': emp.id,
                                        'reviewer_plan': reviewer_plan,
                                        'kra_template_id': kra_template_id
                                    })
                                    other_kra._change_kra_template()
                                    break
                                if res and res.state == 'done' and res.reviewer_plan == 'Month':
                                    other_kra = self.env['kra.evaluation'].create(
                                    {
                                        'employee_id': emp.id,
                                        'reviewer_plan': reviewer_plan,
                                        'kra_template_id': kra_template_id
                                    })
                                    other_kra._change_kra_template()
                                    break
            return {
                'name': _("KRA Evaluation"),
                'type': 'ir.actions.act_window',
                'view_mode': 'tree,form',
                'res_model': 'kra.evaluation',
                'type': 'ir.actions.act_window',
            }
        else:
            raise UserError(_('The Template must be active to create Appraisal!!'))

    def action_create_all_employee_appraisal(self):
        if self.is_active == True:

            for emp in self.department_temp_employee_ids:
                flag = 0 
                template_id = self.id
                reviewer_plan = self.reviewer_plan
                if template_id:
                    kra_template_id = template_id
                    kra_eval = self.env['kra.evaluation'].search([('employee_id','=',emp.id), ('reviewer_plan','=',reviewer_plan)])
                    kra_eval_six_monthly = self.env['kra.evaluation'].search([('employee_id','=',emp.id), ('reviewer_plan','=','Six-Month'),('year','=', str(datetime.datetime.now().year))])
                    kra_eval_three_monthly = self.env['kra.evaluation'].search([('employee_id','=',emp.id), ('reviewer_plan','=','Three-Month'),('year','=', str(datetime.datetime.now().year))])
                    if not kra_eval:
                        kra = self.env['kra.evaluation'].create(
                        {
                            'employee_id': emp.id,
                            'reviewer_plan': reviewer_plan,
                            'kra_template_id': kra_template_id
                        })
                        kra._change_kra_template()
                    else:
                        for rec in kra_eval:
                            if rec and rec.state == 'submit' and rec.reviewer_plan == 'Month':
                                flag = 1
                            elif rec and rec.state == 'submit' and rec.year == str(datetime.datetime.now().year) and rec.reviewer_plan == 'Year':
                                flag = 1
                            elif len(kra_eval_six_monthly) >= 2:
                                flag = 1
                            elif len(kra_eval_three_monthly) >= 4:
                                flag = 1
                        if flag == 0:
                            for res in kra_eval:
                                if res and res.reviewer_plan != 'Month':
                                    other_kra = self.env['kra.evaluation'].create(
                                    {
                                        'employee_id': emp.id,
                                        'reviewer_plan': reviewer_plan,
                                        'kra_template_id': kra_template_id
                                    })
                                    other_kra._change_kra_template()
                                    break  
                                if res and res.state == 'done' and res.reviewer_plan == 'Month':
                                    other_kra = self.env['kra.evaluation'].create(
                                    {
                                        'employee_id': emp.id,
                                        'reviewer_plan': reviewer_plan,
                                        'kra_template_id': kra_template_id
                                    })
                                    other_kra._change_kra_template()
                                    break  
            return {
                'name': _("KRA Evaluation"),
                'type': 'ir.actions.act_window',
                'view_mode': 'tree,form',
                'res_model': 'kra.evaluation',
                'type': 'ir.actions.act_window',
            }
        else:
            raise UserError(_('The Template must be active to create Appraisal!!'))           

    @api.onchange('employee_id')
    def _onchange_employee(self):
        for rec in self:
            if rec.employee_id:
                rec.job_id = rec.employee_id.job_id.id
                rec.department_id = rec.employee_id.department_id.id

    @api.onchange('job_id')
    def _onchange_job(self):
        for rec in self:
            if rec.job_id:
                rec.department_id = rec.job_id.department_id.id

    @api.onchange('evaluation_type')
    def _onchange_evaluation_type(self):
        for rec in self:
            rec.employee_id = False
            rec.job_id = False
            rec.department_id = False
            rec.job_ids = False
            rec.department_temp_employee_ids = False
            if rec.evaluation_type == 'company':
                employee_list = []
                empjob_obj = self.env['hr.employee'].search([('active','=',True)])
                if empjob_obj:
                    for lst in empjob_obj:
                        employee_list.append(lst.id)
                    self.department_temp_employee_ids = [(6,0,employee_list)]
    
    def update_kra_question(self):
        eval_ids = self.env['kra.evaluation'].search([('kra_template_id', '=', self.id), ('state', '=', 'submit')])
        if eval_ids:
            for eval in eval_ids:
                eval._change_kra_template()
                
class kraquestion(models.Model):
    _name = 'kra.question'
    _description = 'KRA Template Questions'

    kr_tmpl_id = fields.Many2one('kra.template', string="Factors")
    sequence = fields.Char(string='S.N.')
    name = fields.Char(string="Questions")
    description = fields.Char(string="Description")
    display_type = fields.Selection([
        ('line_section', 'Section'),
        ('line_note', 'Note'),
    ], default=False, help="Technical field for UX purpose.")
    duration = fields.Char('Duration of Time Assessed')
    