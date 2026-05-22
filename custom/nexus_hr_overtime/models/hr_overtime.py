# -- coding: utf-8 --
from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError
# from odoo.addons.resource.models.resource import HOURS_PER_DAY
from datetime import datetime


class HrOvertime(models.Model):
    _name = 'hr.overtime'
    _description = "HR Overtime"
    _inherit = ['mail.thread', 'mail.activity.mixin']

    def _get_employee_domain(self):
        """Get the domain for the employee field based on the current user."""
        employee = self.env['hr.employee'].search(
            [('user_id', '=', self.env.user.id)], limit=1)
        domain = [('id', '=', employee.id)]
        if self.env.user.has_group('hr.group_hr_user'):
            domain = []
        return domain

    @api.onchange('days_no_tmp')
    def _onchange_days_no_tmp(self):
        self.days_no = self.days_no_tmp

    name = fields.Char('Name', readonly=True,
                    help="Name of the overtime request.")
    employee_id = fields.Many2one('hr.employee', string='Employee',
                                domain=_get_employee_domain,
                                default=lambda
                                self: self.env.user.employee_id.id,
                                required=True,
                                help="Employee for whom the overtime request "
                                    "is made")
    department_id = fields.Many2one('hr.department',
                                    string="Department",
                                    related="employee_id.department_id",
                                    help="Department of the employee.")
    job_id = fields.Many2one('hr.job', string="Job",
                            related="employee_id.job_id",
                            help="Job position of the employee.")
    manager_id = fields.Many2one('res.users', string="Manager",
                                related="employee_id.parent_id.user_id",
                                store=True, help="Manager of the employee.")
    current_user_id = fields.Many2one('res.users',
                                    string="Current User",
                                    related='employee_id.user_id',
                                    default=lambda self: self.env.uid,
                                    store=True,
                                    help="User currently logged in.")
    is_current_user = fields.Boolean('Current User ',
                                    help="Boolean field indicating "
                                    "weather the current user is "
                                    "associated with the overtime "
                                    "request.")
    project_id = fields.Many2one('project.project',
                                string="Project", help="Project associated "
                                                        "with the overtime "
                                                        "request.")
    task_id = fields.Many2one(
        'project.task',
        string="Task",
        help="Task associated with the overtime request.",
        required=True,
        tracking=True,
        domain="[('project_id', '=', project_id)]"
    )
    contract_id = fields.Many2one('hr.contract', string="Contract",
                                related="employee_id.contract_id",
                                help="Contract of the employee")
    state = fields.Selection([('draft', 'Draft'),
                            ('f_approve', 'Waiting'),
                            ('hr_approval', 'HR Approval'),
                            ('approved', 'Approved'),
                            ('refused', 'Refused')], string="state",
                            default="draft", help="State of the overtime "
                                                "request.")
    cancel_reason = fields.Text('Refuse Reason',
                                help="Reason for refusing "
                                    "the overtime request.")
    type = fields.Selection([('cash', 'Cash'), ('leave', 'Leave')],
                            default="leave", required=True, string="Type",
                            help="Type of the overtime request")
    leave_type_id = fields.Many2one(
        'hr.leave.type', string='Leave Type', tracking=True)
    date_from = fields.Date('Date From', tracking=True)
    date_to = fields.Date('Date To', tracking=True)
    leave_id = fields.Many2one('hr.leave.allocation',
                            string="Leave ID", help="Leave associated with "
                                                    "the overtime request.", tracking=True)
    overtime_amount = fields.Float(string='Overtime Amount', readonly=True,
                                help="Amount for overtime based on hours")
    is_payslip_paid = fields.Boolean('Paid in Payslip', readonly=True,
                                    help="Indicates whether the overtime is paid "
                                    "in the payslip.")
    payslip_id = fields.Many2one('hr.payslip', string="Payslip Ref.",
                                readonly=True, help="Related payslip for this overtime.")
    timesheet_ids = fields.One2many(
        'account.analytic.line', 'overtime_id', 'Associated Timesheets')
    normal_hours = fields.Float(
        "Normal Hours", compute='_compute_hours', compute_sudo=True, store=True)
    weekend_hours = fields.Float(
        "Weekend Hours", compute='_compute_hours', compute_sudo=True, store=True)
    total_hours = fields.Float(
        "Total Hours", compute='_compute_hours', compute_sudo=True, store=True)

    @api.depends('timesheet_ids.unit_amount', 'timesheet_ids.date')
    def _compute_hours(self):
        for overtime in self:
            normal_hours = 0.0
            weekend_hours = 0.0

            for line in overtime.timesheet_ids:
                employee = line.employee_id
                calendar = employee.resource_calendar_id

                if calendar and line.date:
                    date = datetime.strptime(str(line.date), '%Y-%m-%d')
                    attendance = calendar.attendance_ids.filtered(
                        lambda a: int(a.dayofweek) == date.weekday())

                    if attendance:
                        normal_hours += line.unit_amount
                    else:
                        weekend_hours += line.unit_amount

            overtime.normal_hours = normal_hours
            overtime.weekend_hours = weekend_hours
            overtime.total_hours = normal_hours + weekend_hours

    @api.onchange('employee_id')
    def _get_defaults(self):
        """ Set default values for fields based on the selected employee."""
        for sheet in self:
            if sheet.employee_id:
                sheet.update({
                    'department_id': sheet.sudo().employee_id.department_id.id,
                    'job_id': sheet.sudo().employee_id.job_id.id,
                    'manager_id': sheet.sudo().employee_id.parent_id.user_id.id,
                })

    def action_submit(self):
        """Submit the overtime request and notify the department first approval manager."""
        for overtime in self:
            if overtime.state != 'draft':
                raise ValidationError(
                    "Only draft overtime requests can be submitted.")

            overtime.sudo().state = 'f_approve'
            responsible = overtime.employee_id.sudo().parent_id.user_id
     
            if responsible:
                activity_type = self.env.ref(
                    'mail.mail_activity_data_todo', raise_if_not_found=False)
                hr_overtime_model = self.env['ir.model'].sudo().search(
                    [('model', '=', 'hr.overtime')], limit=1)

                if activity_type and hr_overtime_model:
                    create_vals = {
                        'activity_type_id': activity_type.id,
                        'summary': 'HR Overtime',
                        'date_deadline': fields.Date.today(),
                        'note': "HR Overtime Requested",
                        'res_model_id': hr_overtime_model.id,
                        'res_id': overtime.id,
                        'user_id': responsible.id,
                    }
                    self.env['mail.activity'].sudo().create(create_vals)
                    
    
    def action_manager_approve(self):
        """Submit the overtime request and notify the manager."""
        for overtime in self:
            manager_approver = overtime.employee_id.sudo().parent_id.user_id
            responsible = overtime.employee_id.sudo().department_id.overtime_second_approver
            
            if manager_approver != self.env.user and not self.env.user.has_group('hr.group_hr_manager'):
                raise ValidationError(
                    "Only Manager or HR Manager can Approve.")
            overtime.sudo().state = 'hr_approval'

            if overtime.manager_id:
                activity_type = self.env.ref(
                    'mail.mail_activity_data_todo', raise_if_not_found=False)
                hr_overtime_model = self.env['ir.model'].sudo().search(
                    [('model', '=', 'hr.overtime')], limit=1)

                if activity_type and hr_overtime_model:
                    create_vals = {
                        'activity_type_id': activity_type.id,
                        'summary': 'HR Overtime',
                        'date_deadline': fields.Date.today(),
                        'note': "HR Overtime Requested",
                        'res_model_id': hr_overtime_model.id,
                        'res_id': overtime.id,
                        'user_id': responsible.id,
                    }
                    self.env['mail.activity'].sudo().create(create_vals)
                    
  
    def action_approve(self):
        """Approve the overtime request and manage leave allocation if needed."""
        for record in self:
            responsible = record.employee_id.sudo().department_id.overtime_second_approver
            if not self.env.user.has_group('hr.group_hr_manager') or not responsible == self.env.user:
                raise ValidationError("Only HR Manager or Overtime Responsible can Approve.")
            if not record.leave_type_id or not record.date_from:
                raise UserError("Leave Type or Validity not Set.")
            if record.type == 'leave':
                company_calendar = self.env.company.resource_calendar_id
                calendar = record.employee_id.resource_calendar_id or company_calendar

                hours_per_day = calendar.hours_per_day
                leave_days = record.total_hours / hours_per_day

                holiday_vals = {
                    'name': f'Allocation for Overtime - {record.name}',
                    'holiday_status_id': record.leave_type_id.id,
                    'number_of_days': leave_days,
                    'date_from': record.date_from,
                    'date_to': record.date_to,
                    'holiday_type': 'employee',
                    'employee_id': record.employee_id.id,
                    'state': 'confirm',
                }

                holiday = self.env['hr.leave.allocation'].sudo().create(
                    holiday_vals)
                holiday.sudo().action_validate()    

                record.sudo().write({'leave_id': holiday.id})

            record.activity_feedback(['mail.mail_activity_data_todo'])
            record.sudo().write({'state': 'approved'})

    def action_reject(self):
        for overtime in self:
            overtime.state = 'refused'

    def action_draft(self):
        for overtime in self:
            overtime.state = 'draft'

    @api.model
    def create(self, values):
        seq = self.env['ir.sequence'].next_by_code('hr.overtime') or '/'
        values['name'] = seq
        return super(HrOvertime, self.sudo()).create(values)

    def unlink(self):
        for overtime in self:
            if overtime.state != 'draft':
                raise UserError(
                    _('You cannot delete request which is not in draft state.'))
        return super(HrOvertime, self).unlink()
    
class HRDepartment(models.Model):
    _inherit = "hr.department"

    overtime_responsible = fields.Many2one('res.users', string='Overtime Responsible')
    overtime_second_approver = fields.Many2one('res.users', string='Overtime Second Approver')
