# -*- coding: utf-8 -*-
from odoo import models, SUPERUSER_ID
import datetime
from odoo.exceptions import UserError
from odoo.addons.hr_pyzk.controllers import controller as c

class UserWizard(models.TransientModel):
    _name = 'user.wizard'

    def import_attendance(self):
        try:
            device_users = self.env['device.users'].search([])
            attendance_object = self.env['device.attendances']
            devices = self.env['devices'].search([('state', '=', 'Active')])

            for device in devices:
                attendances = c.DeviceUsers.get_attendance(device)
                latest_rec = attendance_object.search([('device_id', '=', device.id)], limit=1)

                if latest_rec:
                    latest_datetime = latest_rec.device_datetime + datetime.timedelta(hours=device.difference)
                    all_attendances = [[y.id, x[1], x[2], x[3]] for x in attendances for y in device_users
                                       if int(x[0]) == y.device_user_id and x[2] <= 1 and x[1] > latest_datetime]
                else:
                    all_attendances = [[y.id, x[1], x[2], x[3]] for x in attendances for y in device_users
                                       if int(x[0]) == y.device_user_id and x[2] <= 1]

                for attendance_data in all_attendances:
                    self.env['device.attendances'].create({
                        'device_user_id': attendance_data[0],
                        'device_datetime': attendance_data[1],
                        'channel': 'auto',
                        'employee_id': self.env['device.users'].browse(attendance_data[0]).employee_id.id,
                        'state': 'app',
                        'approved_id': SUPERUSER_ID,
                        'attendance_state': 'notlogged',
                        'device_id': attendance_data[3],
                        'shift_id': self.env['device.users'].browse(attendance_data[0]).employee_id.resource_calendar_id.id,
                    })

        except UserError as e:
            raise UserError(f"Error importing attendance: {e}")

    def employee_attendance(self):
        try:
            device_user_object = self.env['device.users']
            device_attendances_object = self.env['device.attendances']
            odoo_users = device_user_object.search([])

            user_punches2 = []
            all_attendance = []

            for user in odoo_users:
                device_attendances = device_attendances_object.search(
                    [('device_user_id', '=', user.id), ('attendance_state', '=', 'Not Logged')])

                if device_attendances:
                    user_punches = [[int(x.device_user_id), datetime.datetime.strptime(str(x.device_datetime),
                                                                                       '%Y-%m-%d %H:%M:%S'),
                                     x.device_punch] for x in device_attendances]
                    user_punches.sort()
                    attendance = c.DeviceUsers.output_result(user_punches)
                    user_punches2.extend(user_punches)
                    all_attendance.extend(attendance)

                    for record in device_attendances:
                        record.attendance_state = 'Logged'

            return all_attendance

        except UserError as e:
            raise UserError(f"Error processing employee attendance: {e}")

    def combine_attendance(self):
        try:
            valid_attendances = self.employee_attendance()
            combined_attendances_object = self.env['combined.attendances']

            for attendance in valid_attendances:
                combined_attendances_object.create({
                    'device_user_id': int(attendance[0]),
                    'device_date': attendance[1].date(),
                    'device_clockin': attendance[1],
                    'device_clockout': attendance[2],
                })

        except UserError as e:
            raise UserError(f"Error combining attendance: {e}")

    def transfer_attendance(self):
        try:
            combined_attendance_object = self.env['combined.attendances']
            hr_attendance_object = self.env['hr.attendance']
            all_data = combined_attendance_object.search(
                [('state', '=', 'Not Transferred'), ('employee_id', '!=', False)])

            for attendance in all_data:
                hr_attendance_object.create({
                    'employee_id': attendance.employee_id.id,
                    'check_in': attendance.device_clockin,
                    'check_out': attendance.device_clockout,
                })

                attendance.state = 'Transferred'

        except UserError as e:
            raise UserError(f"Error transferring attendance: {e}")
