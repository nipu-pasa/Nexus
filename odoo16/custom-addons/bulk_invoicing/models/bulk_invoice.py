from odoo import fields, models, api
from datetime import datetime
from odoo.exceptions import ValidationError
import logging
_logger = logging.getLogger(__name__)

class ResPartner(models.Model):
    _inherit = 'res.partner'
    student_id = fields.Char(string='Student ID')
    londonmet_id = fields.Char(string='LondonMet ID')
    college_id = fields.Char(string='College ID')
    admission_date = fields.Date(string='Admission Date')
    gender = fields.Selection([
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other')
    ], string='Gender')
    academic_year = fields.Many2one('academic.year', string='Academic Year')
    
    citizenship_number = fields.Char(string='Citizenship/Passport Number')
    birthdate = fields.Date(string='Birthdate')
    father_number = fields.Char(string='Father No')
    mother_number = fields.Char(string='Mother No')
    guardian_number = fields.Char(string='Guardian/Sponsor No')
    father_name = fields.Char(string='Father Name')
    mother_name = fields.Char(string='Mother Name')
    college_email_1 = fields.Char(string='College Email 1')
    college_email_2 = fields.Char(string='College Email 2')
    intake = fields.Many2one('student.intake', string='Intake')
    class_name = fields.Many2one('college.programme', string='Course')
    level = fields.Many2one('student.level', string='Level')
    invoicing_setup = fields.Boolean(string='Invoice Setup')
    partner_id_semester_log_count=fields.Integer(string="Students Count", compute="_compute_student_count")
    @api.model
    def create(self,vals):
        admission_date_str=vals.get('admission_date')
        if admission_date_str:
            admission_date_obj = datetime.strptime(admission_date_str, '%Y-%m-%d')
            year_last_two_digits = admission_date_obj.strftime('%y')
            vals['student_id'] = f'{year_last_two_digits}{vals.get("student_id", "")}' 

        sequence = self.env['ir.sequence'].next_by_code('res.partner')
        vals['student_id'] = f'{vals.get("student_id", "")}{sequence.zfill(4)}'

        res = super(ResPartner, self).create(vals)
        return res
    
    @api.depends()
    def _compute_student_count(self):
        for record in self:
            record['partner_id_semester_log_count'] = self.env['semester.log'].search_count([('partner_id', '=', record.id)])

    def _get_default_category_id(self):
        return self.env['res.partner.category'].search([('name', 'in', ['student', 'Student'])],limit=1)
   

    category_id = fields.Many2many(
        'res.partner.category',
        string="Tags",
        widget="may2many_tags",
        default=_get_default_category_id,
    )
    required_condition=fields.Boolean(compute="compute_has_condition")

    @api.depends('category_id')
    def compute_has_condition(self):
        for record in self:
            if any(category.name.lower() == 'student' for category in record.category_id):
                record.required_condition = True
            else:
                record.required_condition = False
        return record.required_condition
    

class UpdateSemesterWizard(models.TransientModel):
    _name = "update.semester.wizard"
    _description= 'Update Semester Wizard'

    partner_id = fields.Many2many(
            'res.partner',
            string='Students',
            ondelete='restrict',
            domain=[('is_company', '=', False)]
        )

    FILTER_OPTIONS = [
            ('course_id', 'Course'),
            ('level', 'Level'),
            ('intake', 'Intake'),
            # ('semester', 'Semester'),

        ]
        
    filter_option = fields.Selection(FILTER_OPTIONS, string='Filter by')
    course_id = fields.Many2one('college.programme',  string="Course")
    level = fields.Many2one('student.level',  string="Level")
    intake = fields.Many2one('student.intake',  string="Intake")
   
    new_level = fields.Many2one('student.level', string="New Level")

    @api.onchange('course_id')
    def onchange_course_id(self):
        if self.course_id:
            students = self.env['res.partner'].search([('class_name', '=', self.course_id.id)])
            self.partner_id = students
        else:
            self.partner_id = False


    @api.onchange('level')
    def onchange_level_id(self):
        if self.level:
            students = self.env['res.partner'].search([('level', '=', self.level.id)])
            self.partner_id = students
        else:
            self.partner_id = False


    @api.onchange('intake')
    def onchange_intake(self):
        if self.intake:
            students = self.env['res.partner'].search([('intake', '=', self.intake.id)])
            self.partner_id = students
        else:
            self.partner_id = False   

   
        

    def action_update_sem(self):
        # Retrieve the selected new semester and new level
        new_level = self.new_level

        # Update the semester and level fields for selected partners
        selected_students = self.partner_id

        # Create log entries
        log_obj = self.env['semester.log']
        for partner in selected_students:
            # old_semester = partner.semester
            old_level = partner.level

            # Update the semester and level fields for the partner
            partner.write({'level': new_level.id})

            # Create log entry
            log_obj.create_log_entry(partner, old_level, new_level)


class SemesterLog(models.Model):
    _name = 'semester.log'
    _description = 'Semester Log'

    partner_id = fields.Many2one('res.partner', string='Students')
   
    old_level = fields.Many2one('student.level', string='Old Level')
    new_level = fields.Many2one('student.level', string='New Level')
    date = fields.Datetime(string='Date', default=lambda self: fields.Datetime.now())

    def create_log_entry(self, partner, old_level, new_level):
        log_vals = {
            'partner_id': partner.id,
            # 'old_semester': old_semester.id,
            # 'new_semester': new_semester.id,
            'old_level': old_level.id,
            'new_level': new_level.id,
        }
        self.create(log_vals)


class Programmes(models.Model):
    _name = 'college.programme'

    name = fields.Char(string='Name')
    


class BillingPeriods(models.Model):
    _name="billing.period"

    name = fields.Char(string="Billing Period")

class StudentLevels(models.Model):
    _name = 'student.level'

    name = fields.Char(string='Name')

class StudentIntakes(models.Model):
    _name = 'student.intake'

    name = fields.Char(string='Name')

