# -*- coding: utf-8 -*-
import datetime
from datetime import datetime, timedelta
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import logging

_logger = logging.getLogger(__name__)




date_format = "%Y-%m-%d"
RESIGNATION_TYPE = [('resigned', 'Normal Resignation'),
                    ('fired', 'Fired by the company')]


class HrResignation(models.Model):
    _name = 'hr.resignation'
    _inherit = ["mail.activity.mixin", "mail.thread"]
    _rec_name = 'employee_id'

    name = fields.Char(string='Order Reference', required=True, copy=False, readonly=True, index=True,
                       default=lambda self: _('New'))
    active = fields.Boolean(default=True)
    employee_id = fields.Many2one('hr.employee', string="Employee", default=lambda self: self.env.user.employee_id.id,
                                  help='Name of the employee for whom the request is creating')
    department_id = fields.Many2one('hr.department', string="Department", related='employee_id.department_id',
                                    help='Department of the employee')
    resign_confirm_date = fields.Date(string="Confirmed Date",
                                      help='Date on which the request is confirmed by the employee.',
                                      track_visibility="always")
    approved_revealing_date = fields.Date(string="Approved Last Day Of Employee",
                                          help='Date on which the request is confirmed by the manager.',
                                          track_visibility="always")
    # joined_date = fields.Date(string="Join Date", required=False, readonly=True, related="employee_id.joining_date",
    #                           help='Joining date of the employee.i.e Start date of the first contract')
    joined_date = fields.Date(string="Join Date", required=False, readonly=True, related="employee_id.joining_date",
                              help='Joining date of the employee.i.e Start date of the first contract')

    expected_revealing_date = fields.Date(string="Last Day of Employee", required=True,
                                          help='Employee requested date on which he is revealing from the company.')
    reason = fields.Text(string="Reason", required=True, help='Specify reason for leaving the company')
    notice_period = fields.Char(string="Actual Notice Period")

    approved_notice_period = fields.Char(string="Approved Notice Period", compute="_compute_approved_notice_period",track_visibility="always")

    @api.depends('resign_confirm_date', 'approved_revealing_date')
    def _compute_approved_notice_period(self):
        for rec in self:
            if rec.resign_confirm_date and rec.approved_revealing_date:
                start_date = rec.resign_confirm_date
                end_date = rec.approved_revealing_date
                if end_date > start_date:
                    rec.approved_notice_period = (end_date - start_date).days
                else:
                    rec.approved_notice_period = 0
            else:
                rec.approved_notice_period = 0


    # state = fields.Selection(
    #     [('draft', 'Draft'), ('confirm', 'Confirm'), ('approved', 'Approved'), ('cancel', 'Rejected')],
    #     string='Status', default='draft', track_visibility="always")
    state = fields.Selection(
        [('draft', 'Draft'), ('confirm', 'Confirm'), ('approval', 'Approval'), ('approved', 'Approved'), ('cancel', 'Rejected')],
        string='Status', default='draft', track_visibility="always")
    resignation_type = fields.Selection(selection=RESIGNATION_TYPE, help="Select the type of resignation: normal "
                                                                         "resignation or fired by the company")
    read_only = fields.Boolean(string="check field")
    employee_contract = fields.Char(String="Contract")

    responsible_user = fields.Many2one('res.users',required=True)
    flag = fields.Boolean(default=False)


    @api.onchange('employee_id')
    @api.depends('employee_id')
    def _compute_read_only(self):
        """ Use this function to check weather the user has the permission to change the employee"""
        res_user = self.env['res.users'].search([('id', '=', self._uid)])
        print(res_user.has_group('hr.group_hr_user'))
        if res_user.has_group('hr.group_hr_user'):
            self.read_only = True
        else:
            self.read_only = False

    # @api.onchange('employee_id')
    # def set_join_date(self):
    #     self.joined_date = self.employee_id.joining_date if self.employee_id.joining_date else ''

    @api.model
    def create(self, vals):
        # assigning the sequence for the record
        if vals.get('name', _('New')) == _('New'):
            vals['name'] = self.env['ir.sequence'].next_by_code('hr.resignation') or _('New')
        res = super(HrResignation, self).create(vals)
        return res

    @api.constrains('employee_id')
    def check_employee(self):
        # Checking whether the user is creating leave request of his/her own
        for rec in self:
            if not self.env.user.has_group('hr.group_hr_user'):
                if rec.employee_id.user_id.id and rec.employee_id.user_id.id != self.env.uid:
                    raise ValidationError(_('You cannot create request for other employees'))

    @api.onchange('employee_id')
    @api.depends('employee_id')
    def check_request_existence(self):
        # Check whether any resignation request already exists
        for rec in self:
            rec = rec.sudo()
            if rec.employee_id:
                resignation_request = self.env['hr.resignation'].sudo().search([('employee_id', '=', rec.employee_id.id),
                                                                         ('state', 'in', ['confirm', 'approved'])])
                if resignation_request:
                    raise ValidationError(_('There is a resignation request in confirmed or'
                                            ' approved state for this employee'))
                if rec.employee_id:
                    no_of_contract = self.env['hr.contract'].sudo().search([('employee_id', '=', self.employee_id.id)])
                    for contracts in no_of_contract:
                        if contracts.state == 'open':
                            rec.employee_contract = contracts.name
                            rec.notice_period = contracts.notice_days

    @api.constrains('joined_date')
    def _check_dates(self):
        # validating the entered dates
        for rec in self:
            resignation_request = self.env['hr.resignation'].search([('employee_id', '=', rec.employee_id.id),
                                                                     ('state', 'in', ['confirm', 'approved'])])
            if resignation_request:
                raise ValidationError(_('There is a resignation request in confirmed or'
                                        ' approved state for this employee'))

    def confirm_resignation(self):
        if self.joined_date:
            if self.joined_date >= self.expected_revealing_date:
                raise ValidationError(_('Last date of the Employee must be anterior to Joining date'))
            for rec in self:
                rec.state = 'confirm'
                rec.resign_confirm_date = str(datetime.now())
                if rec.employee_id.parent_id:
                    create_vals = {
                        'activity_type_id': '4',
                        'summary': 'Resignation Aprroval',
                        'automated': True,
                        'date_deadline': fields.Date.today(),
                        'note': "Resignation Approval of " + self.employee_id.name,
                        'res_model_id': self.env['ir.model'].search([('model', '=', 'hr.resignation')]).id,
                        'res_id': self.id,
                        'user_id': rec.employee_id.parent_id.user_id.id
                    }
                    self.env['mail.activity'].create(create_vals)
        else:
            raise ValidationError(_('Please set joining date for employee'))

    def cancel_resignation(self):
        for rec in self:
            rec.state = 'cancel'

    def reject_resignation(self):
        for rec in self:
            rec.state = 'cancel'

    def reset_to_draft(self):
        for rec in self:
            rec.state = 'draft'
            rec.employee_id.active = True
            rec.employee_id.resigned = False
            rec.employee_id.fired = False
    
    def unlink(self):
        for rec in self:
            if rec.state != 'draft':
                raise ValidationError(_('Record can only be delteted in Draft State!'))
            return super(HrResignation, self).unlink()

    def manager_approval_resignation(self):
        for rec in self:
            rec.state = 'approval'
            self.activity_feedback(['mail.mail_activity_data_todo'])
            if self.responsible_user:
                create_vals = {
                    'activity_type_id': '4',
                    'summary': 'Resignation Approval',
                    'automated': True,
                    'date_deadline': fields.Date.today(),
                    'res_model_id': self.env['ir.model'].search([('model', '=', 'hr.resignation')]).id,
                    'res_id': self.id,
                    'user_id': self.responsible_user.id
                }
                self.env['mail.activity'].create(create_vals)

    def approve_resignation(self):
        for rec in self:
            if rec.expected_revealing_date and rec.resign_confirm_date:
                rec.state = 'approved'
                no_of_contract = self.env['hr.contract'].search([('employee_id', '=', self.employee_id.id)])
                for contracts in no_of_contract:
                    if contracts.state == 'open':
                        rec.employee_contract = contracts.name
                        # rec.state = 'approved'
                        rec.approved_revealing_date = rec.resign_confirm_date + timedelta(days=contracts.notice_days)
                    else:
                        rec.approved_revealing_date = rec.expected_revealing_date
                    
                # Changing state of the employee if resigning today
                if rec.expected_revealing_date <= fields.Date.today() and rec.employee_id.active:
                    rec.employee_id.active = False
                    # Changing fields in the employee table with respect to resignation
                    rec.employee_id.resign_date = rec.expected_revealing_date
                    if rec.resignation_type == 'resigned':
                        rec.employee_id.resigned = True
                    else:
                        rec.employee_id.fired = True
                    # Removing and deactivating user
                    if rec.employee_id.user_id:
                        rec.employee_id.user_id.active = False
                        rec.employee_id.user_id = None
            else:
                raise ValidationError(_('Please enter valid dates.'))
            self.activity_feedback(['mail.mail_activity_data_todo'])

    def update_employee_status(self):
        resignation = self.env['hr.resignation'].search([('state', '=', 'approved')])
        for rec in resignation:
            if rec.expected_revealing_date <= fields.Date.today() and rec.employee_id.active:
                rec.employee_id.active = False
                # Changing fields in the employee table with respect to resignation
                rec.employee_id.resign_date = rec.expected_revealing_date
                if rec.resignation_type == 'resigned':
                    rec.employee_id.resigned = True
                else:
                    rec.employee_id.fired = True
                # Removing and deactivating user
                if rec.employee_id.user_id:
                    rec.employee_id.user_id.active = False
                    rec.employee_id.user_id = None

    @api.model
    def cron_resign_auto_scheduler(self):
        data_resig = self.env['hr.resignation'].search([('flag','=',False)])
        for record in data_resig: 
            user_id = record.responsible_user.id
            activity_data = {
            'res_id':record.id,
            'res_model_id': self.env['ir.model']._get(record._name).id,
            'activity_type_id': 2,
            'user_id': user_id,
            'date_deadline': record.expected_revealing_date
            }
            self.env['mail.activity'].create(activity_data)
            record.write({'flag':True})

class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    resign_date = fields.Date('Resign Date', readonly=True, help="Date of the resignation")
    resigned = fields.Boolean(string="Resigned", default=False, store=True,
                              help="If checked then employee has resigned")
    fired = fields.Boolean(string="Fired", default=False, store=True, help="If checked then employee has fired")
