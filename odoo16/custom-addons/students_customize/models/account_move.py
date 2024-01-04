from odoo import fields,api,models


class Account(models.Model):
    _inherit="account.move"

    student_id = fields.Char(string="Student ID", related="partner_id.student_id")

    gender = fields.Selection(string="Gender",related ="partner_id.gender")

    birthdate= fields.Date(string="Birthdate",related="partner_id.birthdate")

    londonmetid=fields.Char(string="LondonMet ID",related="partner_id.londonmet_id")
    collegeid=fields.Char(string="College ID",related="partner_id.college_id")
    admissiondate=fields.Date(string="Admission Date",related="partner_id.admission_date")
    academicyear=fields.Many2one(string="Academic Year",related="partner_id.academic_year")
    classname=fields.Many2one(string="Class",related="partner_id.class_name")
    level=fields.Many2one(string="Level",related="partner_id.level")
    # semester=fields.Many2one(string="Semester",related="partner_id.semester")
    intake_id=fields.Many2one(string="Intake",related="partner_id.intake")

