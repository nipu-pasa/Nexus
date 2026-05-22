# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class CombinedAttendances(models.Model):
    _name = "combined.attendances"
    _description = "combined.attendances"
    _order = "device_date desc"

    @api.depends('device_user_id')
    def _compute_get_employee_id(self):
        for record in self:
            if record.device_user_id.employee_id:
                record.employee_id = record.device_user_id.employee_id

    device_user_id = fields.Many2one('device.users', 'Device User ID')
    employee_id = fields.Many2one('hr.employee', 'Related employee')
    device_date = fields.Date(string="Date")
    device_clockin = fields.Datetime(string="Clock In")
    device_clockout = fields.Datetime(string="Clock Out")
    state = fields.Selection([('Not Transferred', 'Not Transferred'),
                              ('Invalid', 'Invalid'), ('Transferred', 'Transferred')],
                             string='Status', default='Not Transferred')
