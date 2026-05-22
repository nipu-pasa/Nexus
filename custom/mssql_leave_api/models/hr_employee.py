from odoo import models, fields


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    emp_id = fields.Integer(string='Employee ID', default=0)
