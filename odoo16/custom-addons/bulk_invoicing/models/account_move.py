from odoo import models, fields


class Account(models.Model):
    _inherit = "account.move"

    student_id = fields.Char(
        string="Student ID", related="partner_id.student_id")

    gender = fields.Selection(string="Gender", related="partner_id.gender")

    birthdate = fields.Date(string="Birthdate", related="partner_id.birthdate")

    londonmetid = fields.Char(string="LondonMet ID",
                              related="partner_id.londonmet_id")
    collegeid = fields.Char(string="College ID",
                            related="partner_id.college_id")
    admissiondate = fields.Date(
        string="Admission Date", related="partner_id.admission_date")

    classname = fields.Many2one(
        string="Course", related="partner_id.class_name")
    level = fields.Many2one(string="Level", related="partner_id.level")

    course_id = fields.Many2one('college.programme',  string="Course")
    lvl_id = fields.Many2one('student.level',  string="Level")
    
    intake_id = fields.Many2one(string="Intake", related="partner_id.intake")
    billing_period = fields.Many2one('billing.period', string="Billing Period")


class AcoountInvoiceReport(models.Model):
    _inherit = 'account.invoice.report'

    intake = fields.Many2one('student.intake', string="Intake")
    course = fields.Many2one('college.programme', string="Course")
    level = fields.Many2one('student.level', string="Level")

    billing_period = fields.Many2one('billing.period', string="Billing Period")

    def _select(self):
        return super()._select() + ", partner.intake as intake, partner.class_name as course, partner.level as level, move.billing_period as billing_period"
