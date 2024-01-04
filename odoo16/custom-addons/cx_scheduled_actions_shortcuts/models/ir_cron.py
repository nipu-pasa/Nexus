from odoo.http import request
from odoo import models,api, _
from datetime import timedelta, datetime
from odoo.exceptions import UserError

import logging
_logger = logging.getLogger(__name__)

ROUNDING_FACTOR = 16


class Employee(models.Model):
    _inherit = "hr.employee"

    @api.model
    def wish_w_ani(self, eid):
        if eid[0] > 0:
            emp = self.env['hr.employee'].search(
                [('id', '=', eid[0])], limit=1)
        if emp:
            if emp.user_id:
                if self.env.user.partner_id.id != emp.user_id.partner_id.id:
                    # construct the message that is to be sent to the user
                    message_text = f'<strong>Happy Work Anniversary</strong> ' \
                                   f'<p>Wishing you all the best in the years ahead!</p>'

                    nam = self.env.user.partner_id.name + ', ' + emp.user_id.partner_id.name
                    channel = self.env['mail.channel'].sudo().search([
                        ('name', '=', nam),
                        ('channel_type', '=', 'chat'),
                        ('channel_partner_ids', 'in', [
                         self.env.user.partner_id.id, emp.user_id.partner_id.id])
                    ],
                        limit=1,
                    )
                    if not channel:
                        # create a new channel
                        channel = self.env['mail.channel'].with_context(mail_create_nosubscribe=True).sudo().create({
                            'channel_partner_ids': [(4, self.env.user.partner_id.id), (4, emp.user_id.partner_id.id)],
                            'channel_type': 'chat',
                            'name': nam,
                            'display_name': nam,
                        })
                    # send a message to the related user
                    channel.message_post(
                        body=message_text,
                        author_id=self.env.user.partner_id.id,
                        message_type="comment",
                        subtype_xmlid="mail.mt_comment",
                    )
                    
                    channel.channel_fold(state='open')

    @api.model
    def wish_bday(self, eid):
        # Check if employee ID is provided and greater than 0
        if eid[0] > 0:
            # Search for the employee with the provided ID
            emp = self.env['hr.employee'].search([('id', '=', eid[0])], limit=1)
        # Check if the employee is found and has a user associated with them
        if emp and emp.user_id: 
            # Check if the current user is not the same as the employee's user  
            if self.env.user.partner_id.id != emp.user_id.partner_id.id:
               # Construct the birthday message
                message_text = f'<strong>Happy Birthday</strong> ' \
                    f'<p>Wish you a very Happy Birthday!</p>'

                channel_name = self.env.user.partner_id.name + ', ' + emp.user_id.partner_id.name
                # Search for an existing chat channel between the two users
                channel = self.env['mail.channel'].sudo().search([
                    ('name', '=', channel_name),
                    ('channel_type', '=', 'chat'),
                    ('channel_partner_ids', 'in', [
                        self.env.user.partner_id.id, emp.user_id.partner_id.id])
                ],
                    limit=1,
                )
                
                # If the channel doesn't exist, create a new one
                if not channel:
                    channel = self.env['mail.channel'].with_context(mail_create_nosubscribe=True).sudo().create({
                        'channel_partner_ids': [(4, self.env.user.partner_id.id), (4, emp.user_id.partner_id.id)],
                        'channel_type': 'chat',
                        'name': channel_name,
                        'display_name': channel_name,
                    })
                    
                # Send a birthday message to the related user
                channel.message_post(
                    body=message_text,
                    author_id=self.env.user.partner_id.id,
                    message_type="comment",
                    subtype_xmlid="mail.mt_comment",
                )
                channel.channel_fold(state='open')

    @api.model
    def get_user_employee_details_leave(self):
        uid = request.session.uid
        user = self.env['res.users'].search([('id', '=', uid)], limit=1)
        if user.has_group('hr.group_hr_manager'):
            flag = True
        else:
            flag = False

        leaves_to_approve = self.env['hr.leave'].sudo().search_count(
            [('state', 'in', ['confirm', 'validate', 'validate1'])])
        today = datetime.strftime(datetime.today(), '%m-%d')
        today_year = datetime.strftime(datetime.today(), '%Y')
        today_tms = datetime.strftime(datetime.today(), '%Y-%m-%d')
        today_tme = datetime.strftime(datetime.today(), '%Y-%m-%d')

        if flag:
            leaves_today = self.env['hr.leave'].sudo().search_count([('request_date_from', '<=', today_tms), (
                'request_date_to', '>=', today_tme), ('state', 'in', ['validate', 'validate1'])])
        else:
            leaves_today = self.env['hr.leave'].sudo().search_count([('request_date_from', '<=', today_tms), ('request_date_to', '>=', today_tme), ('state', 'in', [
                'validate', 'validate1']), '|', ('employee_id.op_manager_id.user_id.id', '=', user.id), ('employee_id.parent_id.user_id.id', '=', user.id)])

        qry1 = """
        select id,name,birthday
        from hr_employee
        WHERE to_char(birthday, 'MM-DD') = '%s' and active is TRUE""" % (today)
        cr1 = self._cr
        cr1.execute(qry1)
        bday_today = cr1.dictfetchall()
        bday_today_len = len(bday_today)

        # for work anniversary
        qry10 = """
                select id,name
                from hr_employee
                WHERE to_char(service_start_date, 'MM-DD') = '%s' 
                and extract(year from service_start_date) != '%s' 
                and active is TRUE""" % (today, today_year)
        cr10 = self._cr
        cr10.execute(qry10)
        w_ani_today = cr10.dictfetchall()
        w_ani_today_len = len(w_ani_today)

        td = datetime.today() + timedelta(days=1)
        td = datetime.strftime(td, '%Y-%m-%d')
        week_last = datetime.today() + timedelta(days=7)
        week_last = datetime.strftime(week_last, '%Y-%m-%d')
        if flag:
            upcoming_leave = self.env['hr.leave'].sudo().search_count([('request_date_to', '>=', td), (
                'request_date_to', '<=', week_last), ('state', 'in', ['validate', 'validate1'])])
        else:
            upcoming_leave = self.env['hr.leave'].sudo().search_count([('request_date_to', '>=', td), ('request_date_to', '<=', week_last), ('state', 'in', [
                'validate', 'validate1']), '|', ('employee_id.op_manager_id.user_id.id', '=', user.id), ('employee_id.parent_id.user_id.id', '=', user.id)])
        qry2 = """select id,name,birthday, 
        (to_char(dob,'ddd')::int-to_char(now(),'ddd')::int+total_days)%total_days as dif
        from (select he.id, he.name, to_char(he.birthday, 'Month dd') as birthday,
        hj.name as job_id , he.birthday as dob, he.active as actv,
        (to_char((to_char(now(),'yyyy')||'-12-31')::date,'ddd')::int) as total_days
        FROM hr_employee he
        join hr_job hj
        on hj.id = he.job_id
        ) birth
        where (to_char(dob,'ddd')::int-to_char(now(),'DDD')::int+total_days)%total_days between 1 and 15
        and actv is TRUE order by dif;"""
        cr2 = self._cr
        cr2.execute(qry2)
        bday_upcoming = cr2.dictfetchall()
        bday_upcoming_len = len(bday_upcoming)

        # upcomming work anniversary
        qry20 = """select *,
                (to_char(dob,'ddd')::int-to_char(now(),'ddd')::int+total_days)%total_days as dif
                from (select he.id, he.name, to_char(he.service_start_date, 'Month dd') as birthday,
                hj.name as job_id , he.service_start_date as dob, he.active as actv,
                (to_char((to_char(now(),'yyyy')||'-12-31')::date,'ddd')::int) as total_days
                FROM hr_employee he
                join hr_job hj
                on hj.id = he.job_id
                ) birth
                where (to_char(dob,'ddd')::int-to_char(now(),'DDD')::int+total_days)%total_days between 1 and 15
                and actv is TRUE order by dif;"""
        cr20 = self._cr
        cr20.execute(qry20)
        w_ani_upcoming = cr20.dictfetchall()
        w_ani_upcoming_len = len(w_ani_upcoming)
        data = {
            'leaves_to_approve': leaves_to_approve,
            'upcoming_leave': upcoming_leave,
            'leaves_today': leaves_today,
            'bday_today': bday_today,
            'bday_upcoming': bday_upcoming,
            'bday_upcoming_len': bday_upcoming_len,
            'bday_today_len': bday_today_len,
            'w_ani_today': w_ani_today,
            'w_ani_upcoming': w_ani_upcoming,
            'w_ani_upcoming_len': w_ani_upcoming_len,
            'w_ani_today_len': w_ani_today_len,
            'flag': flag,
        }
        return data
