from odoo import models, fields, _


class DeviceUsers(models.Model):
    _name = 'device.users'
    _description = 'Device Users'
    _order = "device_user_id"

    active = fields.Boolean(default=True)
    device_user_id = fields.Integer('Device User ID')
    device_uid = fields.Integer('Device UID')
    name = fields.Char('Device User Name')
    employee_id = fields.Many2one('hr.employee', 'Related employee')
    device_id = fields.Many2one('devices', 'Fingerprint Device')
    report_exception = fields.Boolean(default=False)

    _sql_constraints = [
        ('employee_id_uniq', 'unique (employee_id)',
         'It is not possible to relate an employee with a pyzk user '
         'more than once!'),
    ]
