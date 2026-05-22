from odoo import models, fields, _

class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    birthday = fields.Date(index=True)
    service_start_date = fields.Date(index=True)
