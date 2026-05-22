from odoo.exceptions import ValidationError
from odoo import models, fields, api, _
# from pytz import timezone
# from datetime import timedelta


class DeviceAttendances(models.Model):
    _name = "device.attendances"
    _description = "Device Attendances"
    _rec_name = "device_user_id"
    _order = "device_datetime desc"

    device_user_id = fields.Many2one('device.users', 'Device ID')
    employee_id = fields.Many2one(
        'hr.employee', related='device_user_id.employee_id', string='Related employee', store=True)
    device_datetime = fields.Datetime(string="Device Datetime")
    device_punch = fields.Selection([('checkin', 'Check In'), ('breakin', 'Break In'), (
        'breakout', 'Break Out'), ('checkout', 'Check Out')], string='Device Punch')
    attendance_state = fields.Selection(
        [('notlogged', 'Not Logged'), ('logged', 'Logged')], string='Status', default='notlogged')
    channel = fields.Selection(
        [('man', 'Manual'), ('auto', 'From Device')], string='Channel', default='man')
    device_id = fields.Many2one('devices', related='device_user_id.device_id',
                                string='Fingerprint Device', readonly=False, store=True)
    shift_id = fields.Many2one('resource.calendar', 'Shift')
    att_remarks = fields.Char('Remarks')
    state = fields.Selection(
        [('app', 'Approved'), ('nonapp', 'Unapproved')], string='State', default='nonapp')
    approved_id = fields.Many2one('res.users', 'Approved By')
    usr_id = fields.Many2one('res.users', string="User ID", readonly=True)
    active = fields.Boolean('Active', default=True)

    @api.onchange('employee_id')
    def _get_user_id(self):
        """
        Compute method to get the user ID.
        """
        if self.employee_id:
            return self.employee_id.user_id.id

    def approve_attendance(self):
        """
        Method to approve attendance records.
        """
        for rec in self:
            if rec.channel != 'man':
                raise ValidationError(
                    "You can only approve a manual Attendance")

            if rec.state == 'app':
                continue

            emp_obj = self.env['hr.employee'].search(
                [('user_id', '=', self.env.user.id)], limit=1)
            # if not emp_obj:
            #     raise ValidationError(
            #         "Employee not found for the current user")

            if not self.env.user.has_group('hr.group_hr_manager') and rec.employee_id.parent_id.id != emp_obj.id:
                raise ValidationError(
                    "You should be either the manager of the employee or an HR manager for Approval")

            rec.state = 'app'
            rec.approved_id = self.env.user.id

    @api.onchange('employee_id')
    def _shift_name(self):
        """
        Onchange method to set the shift name based on the selected employee.
        """
        for rec in self:
            if rec.employee_id:
                rec.shift_id = rec.employee_id.resource_calendar_id.id
