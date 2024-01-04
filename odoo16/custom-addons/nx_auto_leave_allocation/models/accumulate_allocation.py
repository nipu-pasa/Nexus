# -*- coding: utf-8 -*-

from odoo import api, fields, models, _
from datetime import date, datetime
import logging
_logger = logging.getLogger(__name__)

class HrLeaveType(models.Model):

    _inherit = "hr.leave.type"

    is_accumulate_leave = fields.Boolean(
        "Accumulate Leave", default=False, help='True if it is Accumulate Leave Type. Only One Leave Type can be Accumulate Leave Type!!')
    
    to_accumulate_leave = fields.Boolean(
        "To Accumulate", default=False, help='True if you want to accumulate this leave type.')
    auto_allocate = fields.Boolean("Auto Allocation", default=False,
                                   help='True if you want to automatically create this leave type every year and archive old ones.')
    accumulated_leave=fields.Float("Max Accumulated Leave")

    def _auto_leave_allocation(self, Date=None):
        emp_obj = self.env['hr.employee']
      
        alloc_obj = self.env['hr.leave.allocation']
        
        leave_type_obj = self.env['hr.leave.type'].search(
            [('to_accumulate_leave', '=', True)])
        
        accumulate_leave_type_obj = self.env['hr.leave.type'].search(
            [('is_accumulate_leave', '=', True)], limit=1)
       
        emps = emp_obj.search([])
        
        if Date:
            Date = datetime.strptime(Date, "%Y-%m-%d").date()
        else:
            Date = date.today()
        
        for leave_type in leave_type_obj:
            
            for emp in emps:
               
                # leave allocation to accumulate
                leave_allocation = alloc_obj.search([
                    ('employee_id', '=', emp.id),
                    ('holiday_status_id.active', '=', True),
                    ('holiday_status_id', '=', leave_type.id),
                    ('date_to', '=', Date),
                    ('state', '=', 'validate')
                ])
               
                # total leave allocation for employee
                total_allocation = sum(
                    allocation.number_of_hours_display for allocation in leave_allocation)
                
                # Need to check all the employees for their remaining leaves
                leaves_dict = leave_type.get_employees_days([emp.id])[emp.id]
                
                remaining_leave = leaves_dict[leave_type.id].get(
                    'remaining_leaves', 0.0)
                

                # Need to check total accumulated leave (max accumulated leave == 90 days or 720 hours)
                accumulate_leaves_dict = accumulate_leave_type_obj.get_employees_days([emp.id])[emp.id]
                
                remaining_accumulated_leave = accumulate_leaves_dict[accumulate_leave_type_obj.id].get(
                    'remaining_leaves', 0.0)
                
                max_accumulate_leave = accumulate_leave_type_obj.accumulated_leave

                if remaining_accumulated_leave < max_accumulate_leave and remaining_leave > 0.0:
                    if remaining_leave > (total_allocation / 3):
                        number_of_hours = min(
                            max_accumulate_leave - remaining_accumulated_leave, total_allocation / 3)
                        
                    else:
                        number_of_hours = min(
                            max_accumulate_leave - remaining_accumulated_leave, remaining_leave)
                      

                    vals = {
                        'name': leave_type.name + ' Accumulated for ' + emp.name,
                        'holiday_status_id': accumulate_leave_type_obj.id,
                        'holiday_type': 'employee',
                        'employee_id': emp.id,
                        'number_of_days': number_of_hours / 8,
                    }
                    

                    alloc = alloc_obj.create(vals)
                    
                    alloc.action_validate()
    # Create New Allocation
    def _create_new_allocation(self):
        emp_obj = self.env['hr.employee']
        alloc_obj = self.env['hr.leave.allocation']
        auto_leave_type = self.env['hr.leave.type'].search(
            [('auto_allocate', '=', True)])
        emps = emp_obj.search([])
        for leave_type in auto_leave_type:
            if leave_type.unpaid:
                continue

            custom_leave_alloc_id = self.env['leave.allocation.custom'].search(
                [('leave_type_id', '=', leave_type.id)], limit=1)
            
            if not custom_leave_alloc_id:
                continue

            for emp in emps:
                if emp.company_id != leave_type.company_id:
                    continue

                if emp.job_id.name in ['Intern', 'Data Entry (Part Time)', 'Graphic Designer']:
                    continue

                contract_id = self.env['hr.contract'].search(
                    [('employee_id', '=', emp.id), ('state', '=', 'open')], limit=1)
                
                if not contract_id:
                    continue

                today = date.today()
                end_prob_date = contract_id.act_end_prob_date
                year, month, day = today.year, today.month, today.day
                
                # if today.month == 12 and today.day == 20:
                #     if end_prob_date <= date.today().replace(month=12,day=31):
                #         continue

                alloc_id = alloc_obj.search([
                    ('employee_id', '=', emp.id),
                    ('holiday_status_id', '=', leave_type.id),
                    ('holiday_status_id.active', '=', True),
                    ('date_to', '>=', date.today()),
                    ('state', '=', 'validate')
                ])
                if alloc_id:
                    continue

                # For Start of the Year i.e. Jan 1
                if end_prob_date < today and month == 1 and day == 1:
                    number_of_days = custom_leave_alloc_id.custom_date_ids.filtered(
                        lambda l: l.month == '1' and l.day_from == 1).number_of_alloc_day
                
                # Allocation for employee whose probation ended day before
                elif end_prob_date < today:
                    if end_prob_date.year == year:
                        number_of_days = custom_leave_alloc_id.custom_date_ids.filtered(
                            lambda l: l.month == str(end_prob_date.month) and l.day_from <= end_prob_date.day and l.day_to >= end_prob_date.day).number_of_alloc_day
                    else:
                        number_of_days = custom_leave_alloc_id.custom_date_ids.filtered(
                            lambda l: l.month == '1' and l.day_from == 1).number_of_alloc_day
                else:
                    continue

                vals = {
                    'name': leave_type.name + ' ' + str(year) + ' Allocation for ' + emp.name,
                    'holiday_status_id': leave_type.id,
                    'holiday_type': 'employee',
                    'employee_id': emp.id,
                    'date_from': date.today().replace(day=1),
                    'date_to': date.today().replace(month=12,day=31),
                    'number_of_days': number_of_days,
                }

                alloc = alloc_obj.create(vals)
                alloc.action_validate()

    @api.model
    def _accumulate_leave(self, Date=None):
        """
        This is a scheduler method to accumulate leave for employees.
        --------------------------------------------------------------
        """
        # Accumulate Leaves
        self._auto_leave_allocation(Date)
