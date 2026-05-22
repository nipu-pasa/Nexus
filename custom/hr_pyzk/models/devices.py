from odoo import models, fields, SUPERUSER_ID, _
from odoo.addons.hr_pyzk.controllers import controller as c
from odoo.exceptions import UserError
import datetime
import logging

_logger = logging.getLogger(__name__)


class Devices(models.Model):
    _name = 'devices'
    _description = 'ZK Device'

    active = fields.Boolean(default=True)
    name = fields.Char(string='Device Name')
    ip_address = fields.Char(string='IP Address')
    port = fields.Integer(string='Port', default=4370)
    sequence = fields.Integer(string='Sequence')
    device_password = fields.Char(string='Device Password')
    state = fields.Selection(
        [('Active', 'Active'), ('Inactive', 'Inactive')], string='Status', default='Active')
    difference = fields.Float(string='Time Difference with UTC',
                            help="Please enter the time difference between local and UTC times in hours", default=-5.75)

    def test_connection(self):
        """
        Test connection to the device.
        """
        try:
            with c.ConnectToDevice(self.ip_address, self.port, self.device_password) as conn:
                if conn:
                    return self._get_window_action('show_message1')
                else:
                    _logger.error("Connection to device failed.")
                    raise UserError(_("Connection to device failed."))
        except Exception as e:
            _logger.error(f"Error testing connection to device: {e}")
            raise UserError(_("Error testing connection to device: %s") % e)

    def import_users(self):
        """
        Import users from the device.
        """
        try:
            devices = self.env['devices'].sudo().browse(self.id)
            device_users = c.DeviceUsers.get_users(devices)
            existing_user_ids = self.env['device.users'].sudo().search(
                [('device_id', '=', self.id)]).mapped('device_user_id')

            new_users = [
                {
                    'device_user_id': user.user_id,
                    'device_uid': user.uid,
                    'name': user.name,
                    'device_id': self.id,
                }
                for user in device_users if user.user_id not in existing_user_ids
            ]

            if new_users:
                self.env['device.users'].sudo().create(new_users)
        except Exception as e:
            _logger.error(f"Error importing users from the device: {e}")
            raise UserError(_("Error importing users from the device: %s") % e)

    def import_attendance(self):
        """
        Import attendance from the device.
        """
        try:
            devices = self.env['devices'].browse(self.id)
            device_attendances = c.DeviceUsers.get_attendance(devices)
            existing_attendances = self.env['device.attendances'].search(
                [('device_id', '=', self.id)])
            # today = datetime.datetime.now()
            date_threshold = datetime.datetime.now() - datetime.timedelta(days=15)
            # seven_days_threshold = today + datetime.timedelta(days=7)
            new_attendances = []

            for attendance in device_attendances:
                user_id, attendance_time, punch_type, device_id = attendance
                
                if attendance_time.year != datetime.datetime.now().year:
                    continue
                
                if attendance_time.time() < datetime.time(5, 46, 0):
                    attendance_time = attendance_time.replace(hour=5, minute=46, second=1)
                attendance_time += datetime.timedelta(hours=self.difference)

                if attendance_time > date_threshold:
                    dev_user = self.env['device.users'].sudo().search(
                        [('device_user_id', '=', user_id), ('device_id', '=', self.id)], limit=1)

                    if dev_user:
                        punch_state = {
                            0: 'checkin',
                            1: 'checkout',
                            4: 'breakin',
                            5: 'breakout'
                        }.get(punch_type)

                        # if punch_state:
                        existing_attendance = existing_attendances.filtered(
                            lambda att: att.device_user_id == dev_user and att.device_datetime == attendance_time)
                        if not existing_attendance:
                            employee_id = dev_user.employee_id.id if dev_user.employee_id else False
                            shift_id = dev_user.employee_id.resource_calendar_id.id if dev_user.employee_id else False

                            new_attendances.append({
                                'device_user_id': dev_user.id,
                                'device_datetime': attendance_time,
                                'device_punch': punch_state or False,
                                'channel': 'auto',
                                'employee_id': employee_id,
                                'state': 'app',
                                'approved_id': SUPERUSER_ID,
                                'attendance_state': 'notlogged',
                                'device_id': self.id,
                                'shift_id': shift_id,
                            })

            if new_attendances:
                self.env['device.attendances'].sudo().create(new_attendances)
        except Exception as e:
            _logger.error(f"Error importing attendance from the device: {e}")
            raise UserError(
                _("Error importing attendance from the device: %s") % e)

    def _get_window_action(self, context_key):
        """
        Get window action based on context key.
        """
        return {
            "type": "ir.actions.act_window",
            "res_model": "devices",
            "views": [[False, "form"]],
            "res_id": self.id,
            "target": "main",
            "context": {context_key: True},
        }
