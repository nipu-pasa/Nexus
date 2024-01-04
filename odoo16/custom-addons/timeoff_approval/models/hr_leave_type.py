# -*- coding: utf-8 -*-
from odoo import fields, models, _


class HolidaysType(models.Model):
    _inherit = "hr.leave.type"

    leave_validation_type = fields.Selection([
        ('no_validation', 'No Validation'),
        ('hr', 'By Time Off Officer'),
        ('manager', "By Employee's Approver"),
        ('both', "By Employee's Approver and Time Off Officer"),
        ('multi', "By Employee's Manager, Employee's Approver and Time Off Officer")], default='hr', string='Leave Validation')
