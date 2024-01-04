# -*- coding: utf-8 -*-

from pytz import timezone, UTC
from odoo import fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools.translate import _
from datetime import timedelta


class HrLeave(models.Model):
    _inherit = 'hr.leave'

    is_admin = fields.Boolean(compute="_compute_group")

    def _compute_group(self):
        for rec in self:
            rec.is_admin = self.env.user.has_group('hr.group_hr_manager')

    state = fields.Selection([
        ('draft', 'To Submit'),
        ('cancel', 'Cancelled'),
        ('confirm', 'To Approve'),
        ('validate2', 'Second Approval'),
        ('validate1', 'Third Approval'),
        ('validate', 'Approved'),
        ('refuse', 'Refused')
    ], string='Status', readonly=False, tracking=True, copy=False, default='draft',
        help="The status is set to 'To Submit', when a time off request is created." +
             "\nThe status is 'To Approve', when time off request is confirmed by user." +
             "\nThe status is 'Second Approval', when time off request is approved by Manager." +
             "\nThe status is 'Third Approval', when time off request is approved by Leave Manager." +
             "\nThe status is 'Refused', when time off request is refused." +
             "\nThe status is 'Approved', when time off request is approved by HR.")

    def action_approve(self):
        # if validation_type == 'both' or 'multi': this method is the first approval approval
        # if validation_type != 'both' or 'multi': this method calls action_validate() below
        if any(holiday.state != 'confirm' for holiday in self):
            raise UserError(
                _('Time off request must be confirmed ("To Approve") in order to approve it.'))

        current_employee = self.env.user.employee_id
        self.filtered(lambda hol: hol.validation_type == 'both').write(
            {'state': 'validate1', 'first_approver_id': current_employee.id})

        # for multiple validation
        if not self.employee_id.op_manager_id and self.holiday_status_id.responsible_id == self.employee_id.parent_id.user_id:
            self.filtered(lambda hol: hol.validation_type == 'multi').write({'state': 'validate',
                                                                             'first_approver_id': current_employee.id})
        elif not self.employee_id.op_manager_id and self.holiday_status_id.responsible_id != self.employee_id.parent_id.user_id:
            self.filtered(lambda hol: hol.validation_type == 'multi').write({'state': 'validate1',
                                                                             'first_approver_id': current_employee.id})
        else:
            self.filtered(lambda hol: hol.validation_type == 'multi').write({'state': 'validate2',
                                                                             'first_approver_id': current_employee.id})

        # Post a second message, more verbose than the tracking message
        # for holiday in self.filtered(lambda holiday: holiday.employee_id.user_id):
        #     user_tz = timezone(holiday.tz)
        #     utc_tz = pytz.utc.localize(holiday.date_from).astimezone(user_tz)
        #     holiday.message_post(
        #         body=_(
        #             'Your %(leave_type)s planned on %(date)s has been accepted',
        #             leave_type=holiday.holiday_status_id.display_name,
        #             date=utc_tz.replace(tzinfo=None)
        #         ),
        #         partner_ids=holiday.employee_id.user_id.partner_id.ids)

        self.filtered(lambda hol: not hol.validation_type in [
                      'both', 'multi']).action_validate()
        if not self.env.context.get('leave_fast_create'):
            self.activity_update()
        return True

    def action_second_approve(self):
        if any(holiday.state not in ['confirm', 'validate2'] for holiday in self):
            raise UserError(
                _('Time off request must be confirmed in order to approve it.'))

        is_officer = self.env.user.has_group(
            'hr_holidays.group_hr_holidays_user') or self.env.is_superuser()
        if not is_officer and self.env.user != self.employee_id.op_manager_id.user_id:
            raise UserError(_('You must be %s\'s Operation Manager or Leave Manager to approve this leave') % (
                self.employee_id.name))

        current_employee = self.env.user.employee_id
        self.filtered(lambda hol: hol.validation_type == 'multi').write(
            {'state': 'validate1', 'second_approver_id': current_employee.id})

        # Post a second message, more verbose than the tracking message
        # for holiday in self.filtered(lambda holiday: holiday.employee_id.user_id):
        #     user_tz = timezone(holiday.tz)
        #     utc_tz = pytz.utc.localize(holiday.date_from).astimezone(user_tz)
        #     holiday.message_post(
        #         body=_(
        #             'Your %(leave_type)s planned on %(date)s has been accepted',
        #             leave_type=holiday.holiday_status_id.display_name,
        #             date=utc_tz.replace(tzinfo=None)
        #         ),
        #         partner_ids=holiday.employee_id.user_id.partner_id.ids)

        self.filtered(lambda hol: not hol.validation_type ==
                      'multi').action_validate()
        if not self.env.context.get('leave_fast_create'):
            self.activity_update()
        return True

    def action_refuse(self):
        current_employee = self.env.user.employee_id
        if any(holiday.state not in ['draft', 'confirm', 'validate', 'validate1', 'validate2'] for holiday in self):
            raise UserError(
                _('Time off request must be confirmed or validated in order to refuse it.'))

        validated_holidays = self.filtered(
            lambda hol: hol.state == 'validate1')
        validated_holidays.write(
            {'state': 'refuse', 'first_approver_id': current_employee.id})
        (self - validated_holidays).write({'state': 'refuse',
                                           'second_approver_id': current_employee.id})
        # Delete the meeting
        self.mapped('meeting_id').write({'active': False})
        # If a category that created several holidays, cancel all related
        linked_requests = self.mapped('linked_request_ids')
        if linked_requests:
            linked_requests.action_refuse()

        # Post a second message, more verbose than the tracking message
        for holiday in self:
            if holiday.employee_id.user_id:
                holiday.message_post(
                    body=_('Your %(leave_type)s planned on %(date)s has been refused',
                           leave_type=holiday.holiday_status_id.display_name, date=holiday.date_from),
                    partner_ids=holiday.employee_id.user_id.partner_id.ids)

        self.activity_update()
        return True

    def action_validate(self):
        current_employee = self.env.user.employee_id
        leaves = self._get_leaves_on_public_holiday()
        if leaves:
            raise ValidationError(_('The following employees are not supposed to work during that period:\n %s') % ','.join(
                leaves.mapped('employee_id.name')))

        if any(holiday.state not in ['confirm', 'validate1', 'validate2'] and holiday.validation_type != 'no_validation' for holiday in self):
            raise UserError(
                _('Time off request must be confirmed in order to approve it.'))

        self.write({'state': 'validate'})

        leaves_second_approver = self.env['hr.leave']
        leaves_first_approver = self.env['hr.leave']

        for leave in self:
            if leave.validation_type in ['both', 'multi']:
                leaves_second_approver += leave
            else:
                leaves_first_approver += leave

            if leave.holiday_type != 'employee' or\
                    (leave.holiday_type == 'employee' and len(leave.employee_ids) > 1):
                if leave.holiday_type == 'employee':
                    employees = leave.employee_ids
                elif leave.holiday_type == 'category':
                    employees = leave.category_id.employee_ids
                elif leave.holiday_type == 'company':
                    employees = self.env['hr.employee'].search(
                        [('company_id', '=', leave.mode_company_id.id)])
                else:
                    employees = leave.department_id.member_ids

                conflicting_leaves = self.env['hr.leave'].with_context(
                    tracking_disable=True,
                    mail_activity_automation_skip=True,
                    leave_fast_create=True
                ).search([
                    ('date_from', '<=', leave.date_to),
                    ('date_to', '>', leave.date_from),
                    ('state', 'not in', ['cancel', 'refuse']),
                    ('holiday_type', '=', 'employee'),
                    ('employee_id', 'in', employees.ids)])

                if conflicting_leaves:
                    # YTI: More complex use cases could be managed in master
                    if leave.leave_type_request_unit != 'day' or any(l.leave_type_request_unit == 'hour' for l in conflicting_leaves):
                        raise ValidationError(
                            _('You can not have 2 time off that overlaps on the same day.'))

                    # keep track of conflicting leaves states before refusal
                    target_states = {l.id: l.state for l in conflicting_leaves}
                    conflicting_leaves.action_refuse()
                    split_leaves_vals = []
                    for conflicting_leave in conflicting_leaves:
                        if conflicting_leave.leave_type_request_unit == 'half_day' and conflicting_leave.request_unit_half:
                            continue

                        # Leaves in days
                        if conflicting_leave.date_from < leave.date_from:
                            before_leave_vals = conflicting_leave.copy_data({
                                'date_from': conflicting_leave.date_from.date(),
                                'date_to': leave.date_from.date() + timedelta(days=-1),
                                'state': target_states[conflicting_leave.id],
                            })[0]
                            before_leave = self.env['hr.leave'].new(
                                before_leave_vals)
                            before_leave._compute_date_from_to()

                            # Could happen for part-time contract, that time off is not necessary
                            # anymore.
                            # Imagine you work on monday-wednesday-friday only.
                            # You take a time off on friday.
                            # We create a company time off on friday.
                            # By looking at the last attendance before the company time off
                            # start date to compute the date_to, you would have a date_from > date_to.
                            # Just don't create the leave at that time. That's the reason why we use
                            # new instead of create. As the leave is not actually created yet, the sql
                            # constraint didn't check date_from < date_to yet.
                            if before_leave.date_from < before_leave.date_to:
                                split_leaves_vals.append(
                                    before_leave._convert_to_write(before_leave._cache))
                        if conflicting_leave.date_to > leave.date_to:
                            after_leave_vals = conflicting_leave.copy_data({
                                'date_from': leave.date_to.date() + timedelta(days=1),
                                'date_to': conflicting_leave.date_to.date(),
                                'state': target_states[conflicting_leave.id],
                            })[0]
                            after_leave = self.env['hr.leave'].new(
                                after_leave_vals)
                            after_leave._compute_date_from_to()
                            # Could happen for part-time contract, that time off is not necessary
                            # anymore.
                            if after_leave.date_from < after_leave.date_to:
                                split_leaves_vals.append(
                                    after_leave._convert_to_write(after_leave._cache))

                    split_leaves = self.env['hr.leave'].with_context(
                        tracking_disable=True,
                        mail_activity_automation_skip=True,
                        leave_fast_create=True,
                        leave_skip_state_check=True
                    ).create(split_leaves_vals)

                    split_leaves.filtered(
                        lambda l: l.state in 'validate')._validate_leave_request()

                values = leave._prepare_employees_holiday_values(employees)
                leaves = self.env['hr.leave'].with_context(
                    tracking_disable=True,
                    mail_activity_automation_skip=True,
                    leave_fast_create=True,
                    no_calendar_sync=True,
                    leave_skip_state_check=True,
                    # date_from and date_to are computed based on the employee tz
                    # If _compute_date_from_to is used instead, it will trigger _compute_number_of_days
                    # and create a conflict on the number of days calculation between the different leaves
                    leave_compute_date_from_to=True,
                ).create(values)

                leaves._validate_leave_request()

        leaves_second_approver.write(
            {'second_approver_id': current_employee.id})
        leaves_first_approver.write({'first_approver_id': current_employee.id})

        employee_requests = self.filtered(
            lambda hol: hol.holiday_type == 'employee')
        employee_requests._validate_leave_request()
        if not self.env.context.get('leave_fast_create'):
            employee_requests.filtered(
                lambda holiday: holiday.validation_type != 'no_validation').activity_update()
        return True
    
    def _get_responsible_for_approval(self):
        self.ensure_one()

        responsible = self.env.user

        if self.holiday_type != 'employee':
            return responsible

        if self.validation_type == 'manager' or (self.validation_type == 'both' or self.validation_type == 'multi' and self.state == 'confirm'):
            if self.employee_id.leave_manager_id:
                responsible = self.employee_id.leave_manager_id
            elif self.employee_id.parent_id.user_id:
                responsible = self.employee_id.parent_id.user_id
        elif self.validation_type == 'hr' or (self.validation_type == 'both' or self.validation_type == 'multi' and self.state == 'validate1'):
            if self.holiday_status_id.responsible_id:
                responsible = self.holiday_status_id.responsible_id

        return responsible

    def activity_update(self):
        to_clean, to_do = self.env['hr.leave'], self.env['hr.leave']
        for holiday in self:
            note = _(
                'New %(leave_type)s Request created by %(user)s',
                leave_type=holiday.holiday_status_id.name,
                user=holiday.create_uid.name,
            )
            if holiday.state == 'draft':
                to_clean |= holiday
            elif holiday.state == 'confirm':
                holiday.activity_schedule(
                    'hr_holidays.mail_act_leave_approval',
                    note=note,
                    user_id=holiday.sudo()._get_responsible_for_approval().id or self.env.user.id)
                # For Alternater Manager Schedule Activity
                if holiday.employee_id and holiday.employee_id.alternate_manager_ids:
                    for alter in holiday.employee_id.alternate_manager_ids:
                        holiday.activity_schedule(
                            'hr_holidays.mail_act_leave_approval',
                            note=note,
                            user_id=alter.id)
            elif holiday.state == 'validate2':
                holiday.activity_feedback(
                    ['hr_holidays.mail_act_leave_approval'])
                holiday.activity_schedule(
                    'hr_holidays.mail_act_leave_second_approval',
                    note=note,
                    user_id=holiday.employee_id.op_manager_id.user_id.id or self.env.user.id)
            elif holiday.state == 'validate1':
                holiday.activity_feedback(
                    ['hr_holidays.mail_act_leave_approval'])
                holiday.activity_feedback(
                    ['hr_holidays.mail_act_leave_second_approval'])
                holiday.activity_schedule(
                    'timeoff_approval.mail_act_leave_third_approval',
                    note=note,
                    user_id=holiday.sudo()._get_responsible_for_approval().id or self.env.user.id)
            elif holiday.state == 'validate':
                to_do |= holiday
            elif holiday.state == 'refuse':
                to_clean |= holiday
        if to_clean:
            to_clean.activity_unlink(['hr_holidays.mail_act_leave_approval',
                                     'hr_holidays.mail_act_leave_second_approval', 'timeoff_approval.mail_act_leave_third_approval'])
        if to_do:
            to_do.activity_feedback(['hr_holidays.mail_act_leave_approval',
                                    'hr_holidays.mail_act_leave_second_approval', 'timeoff_approval.mail_act_leave_third_approval'])

    def _check_approval_update(self, state):
        """ Check if target state is achievable. """
        if self.env.is_superuser():
            return

        current_employee = self.env.user.employee_id
        is_officer = self.env.user.has_group(
            'hr_holidays.group_hr_holidays_user')
        is_manager = self.env.user.has_group(
            'hr_holidays.group_hr_holidays_manager')

        for holiday in self:
            val_type = holiday.validation_type

            if not is_manager and state != 'confirm':
                if state == 'draft':
                    if holiday.state == 'refuse':
                        raise UserError(
                            _('Only a Time Off Manager can reset a refused leave.'))
                    if holiday.date_from and holiday.date_from.date() <= fields.Date.today():
                        raise UserError(
                            _('Only a Time Off Manager can reset a started leave.'))
                    if holiday.employee_id != current_employee:
                        raise UserError(
                            _('Only a Time Off Manager can reset other people leaves.'))
                else:
                    if val_type == 'no_validation' and current_employee == holiday.employee_id:
                        continue
                    # use ir.rule based first access check: department, members, ... (see security.xml)
                    holiday.check_access_rule('write')

                    # This handles states validate1 validate and refuse
                    if holiday.employee_id == current_employee:
                        raise UserError(
                            _('Only a Time Off Manager can approve/refuse its own requests.'))

                    if (state == 'validate1' and val_type in ['both', 'multi']) and holiday.holiday_type == 'employee':
                        if not is_officer and self.env.user != holiday.employee_id.leave_manager_id and self.env.user not in holiday.employee_id.alternate_manager_ids:
                            raise UserError(_('You must be either %s\'s manager or Time off Manager to approve this leave') % (
                                holiday.employee_id.name))

                    if (state == 'validate' and val_type == 'manager') and self.env.user != (holiday.employee_id | holiday.sudo().employee_ids).leave_manager_id and self.env.user not in holiday.employee_id.alternate_manager_ids:
                        if holiday.employee_id:
                            employees = holiday.employee_id
                        else:
                            employees = ', '.join(holiday.employee_ids.filtered(
                                lambda e: e.leave_manager_id != self.env.user).mapped('name'))
                        raise UserError(
                            _('You must be %s\'s Manager to approve this leave', employees))

                    if not is_officer and (state == 'validate' and val_type == 'hr') and holiday.holiday_type == 'employee':
                        raise UserError(
                            _('You must either be a Time off Officer or Time off Manager to approve this leave'))
