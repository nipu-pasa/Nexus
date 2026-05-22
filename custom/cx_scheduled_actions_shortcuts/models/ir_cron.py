from odoo import models, fields, api, _
from odoo.http import request
from dateutil.relativedelta import relativedelta
from datetime import datetime, timedelta
import logging
_logger = logging.getLogger(__name__)

class Employee(models.Model):
    _inherit = "hr.employee"

    @api.model
    def wish_work_anniversary(self, employee_id):
        if employee_id and employee_id[0] > 0:
            employee = self.env['hr.employee'].browse(employee_id[0])
            if employee and employee.user_id:
                if self.env.user.partner_id.id != employee.user_id.partner_id.id:
                    today = fields.Date.today()
                    start_date = employee.service_start_date
                    number_of_years = relativedelta(today, start_date).years
                    # Format the message
                    message_text = _('Dear %(employee_name)s,<br/><br/>\
                                    <strong>Happy Work Anniversary!</strong><br/><br/>\
                                    Today marks <strong>%(number_of_years)d years</strong> since you joined our team.\
                                    Wishing you continued success and fulfilment in your journey ahead.<br/>\
                                    Congratulations!', 
                                    employee_name=employee.name.split(' ')[0], number_of_years=number_of_years)

                    channel_name = f"{self.env.user.partner_id.name}, {employee.user_id.partner_id.name}"
                    channel = self.env['mail.channel'].sudo().search([
                        ('name', '=', channel_name),
                        ('channel_type', '=', 'chat'),
                        ('channel_partner_ids', 'in', [
                        self.env.user.partner_id.id, employee.user_id.partner_id.id])
                    ], limit=1)

                    if not channel:
                        channel = self.env['mail.channel'].with_context(mail_create_nosubscribe=True).sudo().create({
                            'channel_partner_ids': [(4, self.env.user.partner_id.id), (4, employee.user_id.partner_id.id)],
                            'channel_type': 'chat',
                            'name': channel_name,
                            'display_name': channel_name,
                        })

                    channel.message_post(
                        body=message_text,
                        author_id=self.env.user.partner_id.id,
                        message_type="comment",
                        subtype_xmlid="mail.mt_comment",
                    )
                    channel.channel_fold(state='open')


    @api.model
    def wish_birthday(self, employee_id):
        if employee_id and employee_id[0] > 0:
            employee = self.env['hr.employee'].browse(employee_id[0])
            if employee and employee.user_id:
                first_name = employee.name.split(' ')[0]
                if self.env.user.partner_id.id != employee.user_id.partner_id.id:
                    message_text = _('<p>Hello {first_name},</p>\
                                     <p>Happy Birthday! Wishing you a fantastic day filled with joy, laughter, \
                                     and all the things that make you smile. May this year ahead bring you \
                                     abundant blessings, success in your endeavors, and countless memorable \
                                     moments. Enjoy your special day to the fullest! </p>').format(first_name=first_name)

                    channel_name = f"{self.env.user.partner_id.name}, {employee.user_id.partner_id.name}"
                    channel = self.env['mail.channel'].sudo().search([
                        ('name', '=', channel_name),
                        ('channel_type', '=', 'chat'),
                        ('channel_partner_ids', 'in', [
                         self.env.user.partner_id.id, employee.user_id.partner_id.id])
                    ], limit=1)

                    if not channel:
                        channel = self.env['mail.channel'].with_context(mail_create_nosubscribe=True).sudo().create({
                            'channel_partner_ids': [(4, self.env.user.partner_id.id), (4, employee.user_id.partner_id.id)],
                            'channel_type': 'chat',
                            'name': channel_name,
                            'display_name': channel_name,
                        })

                    channel.message_post(
                        body=message_text,
                        author_id=self.env.user.partner_id.id,
                        message_type="comment",
                        subtype_xmlid="mail.mt_comment",
                    )
                    channel.channel_fold(state='open')

    @api.model
    def get_user_employee_details_leave(self):
        user_id = request.session.uid
        user = self.env['res.users'].browse(user_id)

        is_hr_manager = user.has_group('hr.group_hr_manager')

        leave_states = ['validate']
        leaves_to_approve = self.env['hr.leave'].sudo().search_count([
            ('state', 'in', leave_states)
        ])

        today = datetime.today()
        today_str = today.strftime('%Y-%m-%d')
        today_month_day = today.strftime('%m-%d')

        if is_hr_manager:
            leaves_today = self.env['hr.leave'].sudo().search_count([
                ('request_date_from', '<=', today_str),
                ('request_date_to', '>=', today_str),
                ('state', 'in', leave_states)
            ])
            _logger.info("Leaves Today ####################### - %s", leaves_today)
            print("Leave Today=======================================", leaves_today)
            _logger.info
        else:
            leaves_today = self.env['hr.leave'].sudo().search_count([
                ('request_date_from', '<=', today_str),
                ('request_date_to', '>=', today_str),
                ('state', 'in', leave_states),
                '|',
                ('employee_id.op_manager_id.user_id', '=', user_id),
                ('employee_id.parent_id.user_id', '=', user_id)
            ])

        employees_birthday_today = self.env['hr.employee'].sudo().search([
            ('birthday', 'like', f'%-{today_month_day}'),
            ('active', '=', True)
        ])
        bday_today_len = len(employees_birthday_today)

        employees_anniversary_today = self.env['hr.employee'].sudo().search([
            ('service_start_date', 'like', f'%-{today_month_day}'),
            ('active', '=', True),
            ('service_start_date', '!=', today)
        ])
        w_ani_today_len = len(employees_anniversary_today)

        tomorrow = today + timedelta(days=1)
        week_last = today + timedelta(days=7)

        if is_hr_manager:
            upcoming_leaves = self.env['hr.leave'].sudo().search_count([
                ('request_date_to', '>=', tomorrow.strftime('%Y-%m-%d')),
                ('request_date_to', '<=', week_last.strftime('%Y-%m-%d')),
                ('state', 'in', leave_states)
            ])
        else:
            upcoming_leaves = self.env['hr.leave'].sudo().search_count([
                ('request_date_to', '>=', tomorrow.strftime('%Y-%m-%d')),
                ('request_date_to', '<=', week_last.strftime('%Y-%m-%d')),
                ('state', 'in', leave_states),
                '|',
                ('employee_id.op_manager_id.user_id', '=', user_id),
                ('employee_id.parent_id.user_id', '=', user_id)
            ])

        upcoming_birthdays = self._get_upcoming_events('birthday', 15)
        bday_upcoming_len = len(upcoming_birthdays)

        upcoming_anniversaries = self._get_upcoming_events('service_start_date', 15)
        w_ani_upcoming_len = len(upcoming_anniversaries)

        data = {
            'leaves_to_approve': leaves_to_approve,
            'upcoming_leave': upcoming_leaves,
            'leaves_today': leaves_today,
            'bday_today': employees_birthday_today.read(['id', 'name', 'birthday']),
            'bday_upcoming': upcoming_birthdays,
            'bday_upcoming_len': bday_upcoming_len,
            'bday_today_len': bday_today_len,
            'w_ani_today': employees_anniversary_today.read(['id', 'name', 'service_start_date']),
            'w_ani_upcoming': upcoming_anniversaries,
            'w_ani_upcoming_len': w_ani_upcoming_len,
            'w_ani_today_len': w_ani_today_len,
            'flag': is_hr_manager,
        }
        return data
    
    @api.model
    def _get_upcoming_events(self, field_name, days):
        today = datetime.today()
        start_date = today + timedelta(days=1)
        end_date = today + timedelta(days=days)
        upcoming_events = []

        while start_date <= end_date:
            today_month_day = start_date.strftime('%m-%d')
            events = self.env['hr.employee'].sudo().search([
                (field_name, 'like', f'%-{today_month_day}'),
                ('active', '=', True)
            ])
            for event in events:
                event_date = getattr(event, field_name)
                formatted_date = event_date.strftime('%B %d')
                upcoming_events.append({
                    'id': event.id,
                    'name': event.name,
                    'date': formatted_date
                })
            start_date += timedelta(days=1)

        return upcoming_events
