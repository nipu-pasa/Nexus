# -*- coding: utf-8 -*-
import calendar
import datetime
from odoo import _, api, fields, models
from odoo.addons.resource.models.resource import HOURS_PER_DAY
from odoo.exceptions import ValidationError


class HolidaysRequest(models.Model):
    _inherit = "hr.leave.type"

    sandwich_exception = fields.Boolean()


class HolidaysRequest(models.Model):
    _inherit = "hr.leave"

    sandwich_rule = fields.Boolean("Sandwich Rule")
    hr_consider_sandwich_rule = fields.Boolean(
        "Apply Sandwich Rule", default=True)

    @api.onchange("number_of_days", "hr_consider_sandwich_rule", "date_from", "date_to")
    def check_leave_type(self):
        if self.holiday_status_id.sandwich_exception:
            if self.hr_consider_sandwich_rule and self.employee_id and self.number_of_days > 1:
                days = set(
                    [
                        calendar.day_name[int(each.dayofweek)]
                        for each in self.employee_id.resource_calendar_id.attendance_ids
                    ]
                )
                for i in range(int(self.number_of_days) - 1):
                    day_name = calendar.day_name[(
                        self.date_from + datetime.timedelta(days=i + 1)).weekday()]
                    self.sandwich_rule = day_name not in days
                    if self.sandwich_rule:
                        break
            else:
                self.sandwich_rule = False
        else:
            if self.hr_consider_sandwich_rule and self.employee_id and ((self.date_to - self.date_from).days + 1) > 15:
                days = set(
                    [
                        calendar.day_name[int(each.dayofweek)]
                        for each in self.employee_id.resource_calendar_id.attendance_ids
                    ]
                )
                for i in range(int(self.number_of_days) - 1):
                    day_name = calendar.day_name[(
                        self.date_from + datetime.timedelta(days=i + 1)).weekday()]
                    self.sandwich_rule = day_name not in days
                    if self.sandwich_rule:
                        break
                else:
                    self.sandwich_rule = False
            else:
                self.sandwich_rule = False

    @api.depends('date_from', 'date_to', 'employee_id', 'hr_consider_sandwich_rule', 'sandwich_rule')
    def _compute_number_of_days(self):
        for holiday in self:
            if not holiday.hr_consider_sandwich_rule or not holiday.sandwich_rule:
                super()._compute_number_of_days()
            elif holiday.date_from and holiday.date_to:
                holiday.number_of_days = (
                    holiday.date_to - holiday.date_from).days + 1
            else:
                holiday.number_of_days = 0
                
    @api.depends('number_of_days', 'hr_consider_sandwich_rule', 'sandwich_rule')
    def _compute_number_of_hours_display(self):
        for holiday in self:
            if not holiday.hr_consider_sandwich_rule or not holiday.sandwich_rule:
                super()._compute_number_of_hours_display()
            else:
                if holiday.number_of_days:
                    calendar = holiday._get_calendar()
                    holiday.number_of_hours_display = (holiday.number_of_days * (calendar.hours_per_day or HOURS_PER_DAY))
                else:
                    holiday.number_of_hours_display = 0

    # @api.constrains("date_from", "date_to", "employee_id")
    # def check_date_from_live(self):
    #     days = set(
    #         [
    #             calendar.day_name[int(each.dayofweek)]
    #             for each in self.employee_id.resource_calendar_id.attendance_ids
    #         ]
    #     )
    #     for date in [self.date_from, self.date_to]:
    #         if date and calendar.day_name[date.weekday()] not in days:
    #             raise ValidationError(_("This day is already a holiday."))
    
    @api.constrains('date_from', 'date_to', 'employee_id')
    def _check_date(self):
        return
    
    @api.constrains('state', 'number_of_days', 'holiday_status_id')
    def _check_holidays(self):
        return
    
    @api.constrains('date_from', 'date_to', 'employee_id')
    def _check_date_state(self):
        return
