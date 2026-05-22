# -*- coding: utf-8 -*-
from odoo import models, fields
from datetime import datetime, timedelta
from pytz import timezone
import calendar


class HrAttendanceXlsxReport(models.AbstractModel):
    _name = 'report.hr_pyzk.hr_pyzk.xlsx'
    _inherit = 'report.report_xlsx.abstract'

    @staticmethod
    def _compute_late_present(attendance_rule, check_in_datetime):
        """
        Compute if the check-in time is late according to the attendance rule.
        """
        try:
            grace_period_start = check_in_datetime.replace(
                hour=int(attendance_rule.hour_from),
                minute=int((attendance_rule.hour_from % 1) * 60),
                second=0,
                microsecond=0,
            )
            return 'Yes' if check_in_datetime > grace_period_start else 'No'
        except Exception as e:
            return 'Error'

    def generate_xlsx_report(self, workbook, data, objs):
        """
        Generate the XLSX report.
        """
        try:
            datas = self.env['device.attendance.report'].browse(data['res_id'])
            self._generate_daily_report(workbook, datas)
        except Exception as e:
            pass

    def _generate_daily_report(self, workbook, datas):
        """
        Generate the daily attendance report.
        """
        sheet = workbook.add_worksheet('Daily Attendance Report')
        self._print_daily_header(datas, workbook, sheet)
        self._print_daily_data(datas, workbook, sheet)
        self._add_conditional_formatting(workbook, sheet)

    def _print_daily_header(self, data, workbook, sheet):
        """
        Print the header for the daily attendance report.
        """
        # Define formats for headers
        format_header_1 = workbook.add_format({
            'font_name': 'Arial', 'font_size': 10, 'align': 'center',
            'valign': 'center', 'bold': True, 'bg_color': '#FFCCCC', 'border': True
        })
        format_header_2 = workbook.add_format({
            'font_name': 'Arial', 'font_size': 10, 'align': 'center',
            'valign': 'center', 'bold': True, 'bg_color': '#CCFFCC', 'border': True
        })

        format_header_1.set_align('vcenter')
        format_header_2.set_align('vcenter')

        sheet.merge_range(
            'C1:E1', f'{data.from_date.strftime("%d %B, %Y")}', format_header_1)
        sheet.merge_range(
            'F1:J1', f'Total {data.from_date.strftime("%B")} Month Balance', format_header_2)

        header_titles = [
            'Present/Absent', 'Late Incoming (Yes/No)', 'Approved/Unapproved Leave',
            'Total Present Days', 'Total Absent Days', 'Total Approved Leaves',
            'Total Unapproved Leaves', 'TOTAL Late Incoming Days'
        ]
        for col_num, title in enumerate(header_titles):
            format_to_use = format_header_1 if col_num < 3 else format_header_2
            sheet.write(1, col_num + 2, title, format_to_use)

        sheet.merge_range('A1:A2', 'S.N.', format_header_1)
        sheet.merge_range('B1:B2', 'Employee Name', format_header_1)
        sheet.merge_range('K1:K2', 'Remarks', format_header_1)
        sheet.merge_range('L1:L2', 'Color Identification', format_header_1)

        # Define color identification
        color_identification = [
            ('L3:L3', 'red', 'Late More than 3 times in a month.'),
            ('L4:L4', 'yellow', 'Absent for more than 3 times in a month'),
            ('L5:L5', 'blue', 'Unapproved leaves frequently')
        ]
        for row, color, description in color_identification:
            sheet.write(row, ' ', workbook.add_format({'bg_color': color}))
            sheet.write(f'M{row[1]}:M{row[1]}', description, format_header_2)

        # Set column widths
        column_widths = {
            'A': 4, 'B': 24, 'C': 15, 'D': 18, 'E': 24, 'F': 16, 'G': 16,
            'H': 20, 'I': 20, 'J': 20, 'K': 16, 'L': 16, 'M': 30
        }
        for col, width in column_widths.items():
            sheet.set_column(f'{col}4:{col}4', width)

    def _print_daily_data(self, data, workbook, sheet):
        """
        Print the daily data for the attendance report.
        """
        # Define formats for data cells
        format_data_1 = workbook.add_format({
            'font_name': 'Arial', 'font_size': 10, 'align': 'center',
            'bold': False, 'bg_color': '#FFCCCC', 'border': True
        })
        format_data_2 = workbook.add_format({
            'font_name': 'Arial', 'font_size': 10, 'align': 'center',
            'bold': False, 'bg_color': '#CCFFCC', 'border': True
        })
        format_region_header = workbook.add_format({
            'font_name': 'Arial', 'font_size': 12, 'align': 'center',
            'bold': True, 'bg_color': '#FFD700', 'border': True
        })

        format_data_1.set_align('vcenter')
        format_data_2.set_align('vcenter')

        attendance_date = data.from_date
        tz = timezone(self.env.context.get('tz') or 'Asia/Kathmandu')

        try:
            # Fetch all relevant user records in one query
            if data.show_all:
                device_user_records = data.device_user_ids or self.env['device.users'].search(
                    [('report_exception','=', False)], order='x_studio_region asc, device_user_id asc')
            else:
                device_user_records = data.device_user_ids or self.env['device.users'].search(
                    [('x_studio_user.active','=', True), ('report_exception','=', False)], order='x_studio_region asc, device_user_id asc')

            unique_device_user_records = {
                user.device_user_id: user for user in device_user_records
            }.values()

            device_user_ids = list({
                user.device_user_id: user.device_user_id for user in device_user_records
            }.values())

            # Monthly Summary
            row = 2
            today = fields.Date.today()
            start_date = attendance_date.replace(day=1)
            end_date = start_date.replace(day=calendar.monthrange(
                start_date.year, start_date.month)[1])
            if end_date > today:
                end_date = today

            # Fetch all attendance records for the month
            monthly_attendance_records = self.env['device.attendances'].search([
                ('device_datetime', '>=', datetime.combine(
                    start_date, datetime.min.time())),
                ('device_datetime', '<=', datetime.combine(
                    end_date, datetime.max.time())),
                ('device_user_id.device_user_id', 'in', device_user_ids)
            ], order='x_studio_region asc, device_datetime asc')

            # Group attendance records by user
            monthly_attendance_dict = {}
            for record in monthly_attendance_records:
                monthly_attendance_dict.setdefault(
                    record.device_user_id.device_user_id, []).append(record)

            current_region = None
            
            for user in unique_device_user_records:
                user_region = user.x_studio_region
                if user_region != current_region:
                    current_region = user_region
                    row += 1
                self._process_monthly_summary(
                    user, start_date, end_date, tz, sheet, row, format_data_2, monthly_attendance_dict)
                row += 1

            # Fetch all attendance records for the given date
            start_datetime = datetime.combine(
                attendance_date, datetime.min.time())
            end_datetime = datetime.combine(
                attendance_date, datetime.max.time())
            attendance_records = self.env['device.attendances'].search([
                ('device_datetime', '>=', start_datetime),
                ('device_datetime', '<=', end_datetime),
                ('device_user_id.device_user_id', 'in', device_user_ids)
            ], order='device_datetime asc')

            # Group attendance records by user
            attendance_dict = {}
            for record in attendance_records:
                attendance_dict.setdefault(
                    record.device_user_id.device_user_id, []).append(record)

            row = 2
            current_region = None
            count = 0
            for user in unique_device_user_records:
                count += 1
                user_region = user.x_studio_region
                # Insert a region header when region changes
                if user_region != current_region:
                    current_region = user_region
                    sheet.merge_range(row, 0, row, 9, f"Region: {current_region}", format_region_header)
                    row += 1
                self._process_daily_data(
                    user, attendance_date, tz, sheet, row, count, format_data_1, attendance_dict)
                row += 1

        except Exception as e:
            pass

    def _process_monthly_summary(self, user, start_date, end_date, tz, sheet, row, format_data, monthly_attendance_dict):
        """
        Process and write the monthly summary for a user.
        """
        try:
            present_count = absent_count = total_approved_leave = total_unapproved_leave = total_late_incoming = 0.0
            week_days = self._get_week_days(user)

            current_date = start_date
            delta = timedelta(days=1)

            while current_date <= end_date:
                attendance_record = next((rec for rec in monthly_attendance_dict.get(
                    user.device_user_id, []) if rec.device_datetime.date() == current_date), None)

                if attendance_record:
                    is_late = 'Yes' if attendance_record.mail_send else 'No'

                    leave_today = self._get_leave_today(user, current_date)
                    if leave_today:
                        if leave_today.state == 'validate':
                            if leave_today.request_unit_half or leave_today.request_unit_hours:
                                total_approved_leave += leave_today.number_of_days_display
                            else:
                                total_approved_leave += 1
                        else:
                            if leave_today.request_unit_half or leave_today.request_unit_hours:
                                total_unapproved_leave += leave_today.number_of_days_display
                            else:
                                total_unapproved_leave += 1

                    if is_late == 'Yes':
                        total_late_incoming += 1
                    present_count += 1
                else:
                    leave_today = self._get_leave_today(user, current_date)
                    if leave_today:
                        if leave_today.state == 'validate':
                            if leave_today.request_unit_half or leave_today.request_unit_hours:
                                total_approved_leave += leave_today.number_of_days_display
                            else:
                                total_approved_leave += 1
                        else:
                            if leave_today.request_unit_half or leave_today.request_unit_hours:
                                total_unapproved_leave += leave_today.number_of_days_display
                            else:
                                total_unapproved_leave += 1
                    else:
                        if (calendar.day_name[current_date.weekday()]) in week_days:
                            absent_count += 1

                current_date += delta

            # Write the summary to the worksheet
            summary_data = [
                present_count, absent_count, total_approved_leave, total_unapproved_leave, total_late_incoming
            ]
            for col, data in enumerate(summary_data, start=5):
                sheet.write(row, col, data, format_data)

        except Exception as e:
            pass

    def _process_daily_data(self, user, attendance_date, tz, sheet, row, count, format_data, attendance_dict):
        """
        Process and write the daily data for a user.
        """
        try:
            attendance_record = next((rec for rec in attendance_dict.get(
                user.device_user_id, []) if rec.device_datetime.date() == attendance_date), None)

            if attendance_record:
                is_late = 'Yes' if attendance_record.mail_send else 'No'

                leave_today = self._get_leave_today(user, attendance_date)
                if leave_today:
                    if leave_today.state == 'validate':
                        leave_status = 'Approved Leave'
                    else:
                        leave_status = 'Unapproved Leave'
                else:
                    leave_status = '--'

                data = ['Present', is_late, leave_status]
            else:
                leave_today = self._get_leave_today(user, attendance_date)
                if leave_today:
                    if leave_today.state == 'validate':
                        leave_status = 'Approved Leave'
                    else:
                        leave_status = 'Unapproved Leave'
                else:
                    leave_status = '--'

                data = ['Absent', 'No', leave_status]

            # sheet.write(row, 0, row - 1, format_data)
            sheet.write(row, 0, count, format_data)
            sheet.write(row, 1, user.x_studio_user.name or user.name, format_data)
            for col, value in enumerate(data, start=2):
                sheet.write(row, col, value, format_data)

        except Exception as e:
            pass

    def _get_week_days(self, user):
        """
        Get the working days for a user.
        """
        try:
            if user.x_studio_user:
                return set(
                    [
                        calendar.day_name[int(each.dayofweek)]
                        for each in user.x_studio_user.resource_calendar_id.attendance_ids
                    ]
                )
            return set(
                    [
                        calendar.day_name[int(each.dayofweek)]
                        for each in self.env.company.resource_calendar_id.attendance_ids
                    ]
                )
        except Exception as e:
            return []

    def _get_leave_today(self, user, date):
        """
        Get leave record for a user on a specific date.
        """
        try:
            return self.env['hr.leave'].search([
                ('employee_id', '=', user.x_studio_user.id),
                ('request_date_from', '<=', date),
                ('request_date_to', '>=', date),
                ('state', 'not in', ['draft', 'refuse', 'cancel'])
            ], limit=1)
        except Exception as e:
            return None

    def _add_conditional_formatting(self, workbook, sheet):
        """
        Add conditional formatting to the report.
        """
        try:
            format_red = workbook.add_format({'bg_color': 'red'})
            format_yellow = workbook.add_format({'bg_color': 'yellow'})
            format_blue = workbook.add_format({'bg_color': 'blue'})

            sheet.conditional_format('G3:G1000', {
                                     'type': 'cell', 'criteria': '>', 'value': 3, 'format': format_yellow})
            sheet.conditional_format(
                'H3:H1000', {'type': 'cell', 'criteria': '>', 'value': 3, 'format': format_blue})
            sheet.conditional_format(
                'I3:I1000', {'type': 'cell', 'criteria': '>', 'value': 3, 'format': format_red})
        except Exception as e:
            pass
