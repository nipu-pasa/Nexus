from odoo import models, fields, api
from odoo.exceptions import UserError, ValidationError




class HRDepInherited(models.Model):
    _inherit = "hr.department"

    responsible_salary_adv_app = fields.Many2many('res.users', string='Advance Approval Responsible')
    responsible_salary_adv = fields.Many2one('res.users', string='Advance Responsible')
    advance_salary_limit = fields.Float(string="Advance Salary Limit")
    req_count = fields.Integer(string="Advance Salary Request Limit")

