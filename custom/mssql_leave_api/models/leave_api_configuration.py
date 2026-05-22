from odoo import models, fields, _
from odoo.addons.mssql_leave_api.controllers import mssql_connect as c
from odoo.exceptions import UserError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)


class LeaveApiConfiguration(models.Model):
    _name = 'leave.api.configuration'
    _description = 'Leave API Configuration'

    name = fields.Char(string='Name', required=True)
    server = fields.Char(string='Server', required=True)
    port = fields.Integer(string='Port', required=True)
    user = fields.Char(string='User', required=True)
    password = fields.Char(string='Password', required=True)
    database = fields.Char(string='Database', required=True)
    time_difference = fields.Float(string='Time Difference with UTC',
                                   help="Enter the time difference between local and UTC times in hours.",
                                   default=5.75)
    date_threshold = fields.Datetime(string='Date Threshold', required=True)
    active = fields.Boolean(string='Active', default=True)

    def test_connection(self):
        """
        Test connection to the MSSQL Server.
        """
        try:
            with c.MSSQLConnectionManager(
                self.server,
                self.port,
                self.user,
                self.password,
                self.database
            ) as connection:
                if connection:
                    return self._get_window_action('show_message')
                else:
                    raise UserError(_("Connection to server failed."))
        except Exception as e:
            _logger.error(f"Error testing connection to server: {e}")
            raise UserError(_("Error testing connection to server: %s") % e)

    def import_leave_details(self):
        """
        Import leave data from the MSSQL server.
        """
        try:
            employees = self.env['hr.employee'].sudo().search([('emp_id', '!=', 0)])
            leave_data = c.LeaveDataManager.get_leave_records(self, employees)
            self._process_leave_data(leave_data)
        except Exception as e:
            _logger.error(f"Import error: {e}")
            raise UserError(_("Error importing leave details: %s") % e)

    def _process_leave_data(self, leave_data):
        """
        Process the imported leave data and create leave records if they do not already exist.
        """
        LeaveModel = self.env['hr.leave'].sudo()
        EmployeeModel = self.env['hr.employee'].sudo()

        holiday_status = self.env.ref('hr_holidays.holiday_status_unpaid')

        emp_ids = list(set(record[0] for record in leave_data))
        employees = {emp.emp_id: emp for emp in EmployeeModel.search([('emp_id', 'in', emp_ids)])}

        leave_entries = []
        
        for emp_id, leave_date, remarks in leave_data:
            employee = employees.get(int(emp_id))
            if not employee:
                continue
            
            working_hours = self._get_full_working_hours(employee, leave_date)
            if not working_hours:
                continue
            
            request_date_from, request_date_to = working_hours

            existing_record = LeaveModel.search_count([
                ('employee_id', '=', employee.id),
                ('date_from', '=', request_date_from),
                ('date_to', '=', request_date_to)
            ])

            if not existing_record:
                leave_entries.append({
                    'holiday_status_id': holiday_status.id,
                    'employee_id': employee.id,
                    'date_from': request_date_from,
                    'date_to': request_date_to,
                    'name': remarks,
                })

        if leave_entries:
            try:
                leave_records = LeaveModel.create(leave_entries)
                leave_records.sudo().action_approve()
                leave_records.sudo().action_validate()
            except Exception as e:
                pass

    def _get_window_action(self, context_key):
        """
        Get window action based on context key.
        """
        return {
            "type": "ir.actions.act_window",
            "res_model": "leave.api.configuration",
            "views": [[False, "form"]],
            "res_id": self.id,
            "target": "main",
            "context": {context_key: True},
        }
        
    def _get_full_working_hours(self, employee, leave_date):
        """
        Retrieve the earliest start time and latest end time for a given date from the employee's work schedule.
        
        Args:
            employee (record): Employee record.
            leave_date (date): Date for which leave is being requested.
        
        Returns:
            tuple: (request_date_from, request_date_to) as datetime objects or None if no working hours exist.
        """
        calendar = employee.resource_calendar_id
        if not calendar:
            return None
        
        weekday = str(leave_date.weekday())

        attendances = self.env['resource.calendar.attendance'].sudo().search([
            ('calendar_id', '=', calendar.id),
            ('dayofweek', '=', weekday),
        ])

        if not attendances:
            return None

        start_time = min(attendances.mapped('hour_from'))
        end_time = max(attendances.mapped('hour_to'))

        request_date_from = datetime.combine(leave_date, (datetime.min + timedelta(hours=start_time)).time()) - timedelta(hours=self.time_difference)
        request_date_to = datetime.combine(leave_date, (datetime.min + timedelta(hours=end_time)).time()) - timedelta(hours=self.time_difference)

        return request_date_from, request_date_to

