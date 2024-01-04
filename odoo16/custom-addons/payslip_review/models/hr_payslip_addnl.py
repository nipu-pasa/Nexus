from odoo import fields, models, tools, api, _
from odoo.exceptions import UserError
from datetime import datetime, date, timedelta, time
from dateutil.relativedelta import relativedelta
from odoo.addons.resource.models.resource import HOURS_PER_DAY
import calendar
import babel

# import logging
# _logger = logging.getLogger(__name__)


class HrSalaryRuleTaxation(models.Model):
    _inherit = 'hr.salary.rule'

    sal_rule_type = fields.Selection([
        ('is_taxable_salary', 'Is Taxable Salary'),
        ('is_net_salary', 'Is Net Salary'),
        ('is_var_income', 'Is Var Income'),
        ('is_gross', 'IS Gross'),
        ('is_advance', 'IS Advance'),
        ('is_sst', 'IS SST'),
        ('is_ssf', 'IS SSF'),
        ('is_ssfr', 'IS SSFR'),
        ('is_tds', 'Is TDS'),
        ('is_gra', 'Is Gratuity'),
        ('is_pf', 'Is PF'),
        ('is_cit', 'Is CIT'),
        ('is_tds_adj', 'IS TDS Adjustment'),
        ('is_insurance', 'Is Insurance'),
        ('is_fa', 'Is Festival Allowance'),
        ('others', 'Others'),
    ], string='Salary Rule Type',  default='others')


class PayrollInheritTaxation(models.Model):
    _inherit = 'hr.payslip'

    ssf_previous = fields.Float('Prorated SSF', readonly=True)
    pf_previous = fields.Float('Prorated PF', readonly=True)
    gra_previous = fields.Float('Prorated Gratuity', readonly=True)
    insurance_previous = fields.Float('Prorated Insurance', readonly=True)
    user_id = fields.Many2one(
        'res.users', 'Current User', default=lambda self: self.env.user)
    tax_hr_lines_ids = fields.Many2one(
        'hr.tax.info', string='Related TAX Book', required=True)
    flag = fields.Boolean('Flag', default=False)
    is_resigned = fields.Boolean(default=False)
    worked_days = fields.Integer('Worked Days', readonly=True)
    is_locked = fields.Boolean(default=False)
    month = fields.Selection(
        [('1', 'Janurary'),
         ('2', 'Feburary'),
            ('3', 'March'),
            ('4', 'April'),
            ('5', 'May'),
            ('6', 'June'),
            ('7', 'July'),
            ('8', 'August'),
            ('9', 'September'),
            ('10', 'October'),
            ('11', 'November'),
            ('12', 'December'),
            ('13', 'Dashain')
         ], string="Month", states={'draft': [('readonly', False)]}, track_visibility='onchange')
    pb_type = fields.Selection(
        [('1', 'Threshold 90%'),
         ('2', 'Target 100%'),
            ('3', 'Stretch 115%'),
         ], string="PB Type", states={'draft': [('readonly', False)]}, track_visibility='onchange')

    def onchange_employee_id(self, date_from, date_to, employee_id=False, contract_id=False, month=False):
        # defaults
        res = {
            'value': {
                'line_ids': [],
                # delete old input lines
                'input_line_ids': [(2, x,) for x in self.input_line_ids.ids],
                # delete old worked days lines
                'worked_days_line_ids': [(2, x,) for x in self.worked_days_line_ids.ids],
                # 'details_by_salary_head':[], TODO put me back
                'name': '',
                'contract_id': False,
                'struct_id': False,
            }
        }
        if (not employee_id) or (not date_from) or (not date_to):
            return res
        ttyme = datetime.combine(fields.Date.from_string(date_from), time.min)
        employee = self.env['hr.employee'].browse(employee_id)
        locale = self.env.context.get('lang') or 'en_US'

        if month == '13':
            res['value'].update({
                'name': _('Dashain Bonus of %s for %s') % (
                    employee.name, tools.ustr(babel.dates.format_date(date=ttyme, format='YYYY', locale=locale))),
                'company_id': employee.company_id.id,
            })
        else:
            res['value'].update({
                'name': _('Salary Slip of %s for %s') % (
                    employee.name, tools.ustr(babel.dates.format_date(date=ttyme, format='MMMM-y', locale=locale))),
                'company_id': employee.company_id.id,
            })

        if not self.env.context.get('contract'):
            # fill with the first contract of the employee
            contract_ids = self.get_contract(employee, date_from, date_to)
        else:
            if contract_id:
                # set the list of contract for which the input have to be filled
                contract_ids = [contract_id]
            else:
                # if we don't give the contract, then the input to fill should be for all current contracts of the employee
                contract_ids = self.get_contract(employee, date_from, date_to)

        if not contract_ids:
            return res
        contract = self.env['hr.contract'].browse(contract_ids[0])
        res['value'].update({
            'contract_id': contract.id
        })
        if month == '13':
            struct = self.env['hr.payroll.structure'].search(
                [('id', '=', 30)], limit=1)
            if not struct:
                return res
        else:
            struct = contract.struct_id
            if not struct:
                return res
        res['value'].update({
            'struct_id': struct.id,
        })
        # computation of the salary input
        contracts = self.env['hr.contract'].browse(contract_ids)
        # worked_days_line_ids = self.get_worked_day_lines(contracts, date_from, date_to)
        input_line_ids = self.get_inputs(contracts, date_from, date_to)
        res['value'].update({
            # 'worked_days_line_ids': worked_days_line_ids,
            'input_line_ids': input_line_ids,
        })
        return res

    @api.onchange('month')
    def onchange_month(self):
        for rec in self:
            if rec.month:
                if rec.month != '13':
                    yr = (datetime.now().year)
                    rec.date_from = date(yr, int(rec.month), 1)
                    de = date(yr, int(rec.month), 1)
                    rec.date_to = rec.last_day_of_month(de)

    def last_day_of_month(self, any_day):
        # this will never fail
        # get close to the end of the month for any day, and add 4 days 'over'
        next_month = any_day.replace(day=28) + timedelta(days=4)
        # subtract the number of remaining 'overage' days to get last day of current month, or said programattically said, the previous day of the first of next month
        return next_month - timedelta(days=next_month.day)

    @api.onchange('employee_id')
    def default_txd_id(self):
        if self.employee_id:
            self.tax_hr_lines_ids = self.contract_id.tax_book_id.id

    def action_calc_sal_tax(self):
        payslip = self.env['hr.payslip'].browse(self.id)
        if payslip and not payslip.is_locked:
            payslip.compute_sheet()
            payslip.action_calc_tax()

    def _get_calendar(self):
        self.ensure_one()
        return self.employee_id.resource_calendar_id or self.env.company.resource_calendar_id

    def action_unlock(self):
        for rec in self:
            rec.is_locked = False

    def action_lock(self):
        for rec in self:
            rec.is_locked = True

    def action_payslip_done(self):
        for rec in self:
            hr_tax_info = self.env['hr.tax.info'].search(
                [('contract_id', '=', rec.contract_id.id), ('state', '=', 'running')], limit=1)
            if hr_tax_info:
                hr_tax_info.tax_hr_id.filtered(lambda l: l.month == rec.month and l.year == str(
                    rec.date_to.year)).state = 'confirmed'
                hr_tax_info.calc_tax_paid()
            return rec.write({'state': 'done', 'is_locked': True})

    def compute_sheet(self):
        for payslip in self:
            if not payslip.is_locked:
                number = payslip.number or self.env['ir.sequence'].next_by_code(
                    'salary.slip')
                # delete old payslip lines
                payslip.line_ids.unlink()
                # set the list of contract for which the rules have to be applied
                # if we don't give the contract, then the rules to apply should be for all current contracts of the employee
                contract_ids = payslip.contract_id.ids or \
                    self.get_contract(payslip.employee_id,
                                      payslip.date_from, payslip.date_to)
                lines = [(0, 0, line) for line in self._get_payslip_lines(
                    contract_ids, payslip.id)]
                payslip.write({'line_ids': lines, 'number': number})
            return True

    def calculate_previous_values(self, payslip, res_obj, increment_obj):
        """
        Calculate previous values for SSF, PF, GRA, and insurance.
        """
        BASIC_SALARY_USE = payslip.contract_id.basic_sal

        if increment_obj:
            increment_obj = increment_obj[0]
            BASIC_SALARY_USE = increment_obj.prev_sal * 0.65

        ssf_previous = pf_previous = gra_previous = insurance_previous = 0.0

        if not res_obj:
            if increment_obj and increment_obj.effective_date > payslip.contract_id.act_end_prob_date:
                ssf_prev_days = min(increment_obj.effective_date.day, 30) - \
                    min(payslip.contract_id.act_end_prob_date.day, 30)
                ssf_days = 30 - min(increment_obj.effective_date.day, 30) + 1
                ssf_previous = ssf_prev_days * \
                    (BASIC_SALARY_USE*0.31/30) + ssf_days * \
                    (payslip.contract_id.basic_sal*0.31/30)
                pf_previous = ssf_prev_days * \
                    (BASIC_SALARY_USE*0.10/30) + ssf_days * \
                    (payslip.contract_id.basic_sal*0.10/30)
                gra_previous = ssf_prev_days * \
                    (BASIC_SALARY_USE*0.0833/30) + ssf_days * \
                    (payslip.contract_id.basic_sal*0.0833/30)
                insurance_previous = ssf_prev_days * \
                    (BASIC_SALARY_USE*0.0167/30) + ssf_days * \
                    (payslip.contract_id.basic_sal*0.0167/30)

            else:
                ssf_previous_days = 30 - \
                    min(payslip.contract_id.act_end_prob_date.day, 30)
                ssf_previous = ssf_previous_days * \
                    (payslip.contract_id.basic_sal*0.31/30)
                pf_previous = ssf_previous_days * \
                    (payslip.contract_id.basic_sal*0.10/30)
                gra_previous = ssf_previous_days * \
                    (payslip.contract_id.basic_sal*0.0833/30)
                insurance_previous = ssf_previous_days * \
                    (payslip.contract_id.basic_sal*0.0167/30)

        else:
            if increment_obj and increment_obj.effective_date > payslip.contract_id.act_end_prob_date:
                ssf_prev_days = min(increment_obj.effective_date.day, 30) - \
                    min(payslip.contract_id.act_end_prob_date.day, 30)
                ssf_days = min(res_obj.approved_revealing_date.day, 30) - \
                    min(increment_obj.effective_date.day, 30) + 1
                ssf_previous = ssf_prev_days * \
                    (BASIC_SALARY_USE*0.31/30) + ssf_days * \
                    (payslip.contract_id.basic_sal*0.31/30)
                pf_previous = ssf_prev_days * \
                    (BASIC_SALARY_USE*0.10/30) + ssf_days * \
                    (payslip.contract_id.basic_sal*0.10/30)
                gra_previous = ssf_prev_days * \
                    (BASIC_SALARY_USE*0.0833/30) + ssf_days * \
                    (payslip.contract_id.basic_sal*0.0833/30)
                insurance_previous = ssf_prev_days * \
                    (BASIC_SALARY_USE*0.0167/30) + ssf_days * \
                    (payslip.contract_id.basic_sal*0.0167/30)

            elif res_obj.approved_revealing_date > payslip.contract_id.act_end_prob_date:
                ssf_previous_days = min(res_obj.approved_revealing_date.day, 30) - min(
                    payslip.contract_id.act_end_prob_date.day, 30)
                ssf_previous = ssf_previous_days * \
                    (payslip.contract_id.basic_sal*0.31/30)
                pf_previous = ssf_previous_days * \
                    (payslip.contract_id.basic_sal*0.10/30)
                gra_previous = ssf_previous_days * \
                    (payslip.contract_id.basic_sal*0.0833/30)
                insurance_previous = ssf_previous_days * \
                    (payslip.contract_id.basic_sal*0.0167/30)

        payslip.ssf_previous = ssf_previous
        payslip.pf_previous = pf_previous
        payslip.gra_previous = gra_previous
        payslip.insurance_previous = insurance_previous

    def action_load_salary_data(self):
        """
        Action to load salary data into the payslip.
        """
        payslip = self.env['hr.payslip'].browse(self.id)
        for payslip in self:
            # Check if payslip is not locked
            if payslip and not payslip.is_locked:

                absent_hrs = paid_absent_hrs = allocation_count = accumulated_leave_count = accumulated_leave_taken = tot_overtime_amt = tot_overtime_hrs = resign_absent_hours = 0.0
                k = pk = []

                overtime_line_ids = self.env['hr.employee.overtime.line'].search([
                    ('hr_employee_ot_id.employee_id', '=', payslip.employee_id.id),
                    ('date', '>=', payslip.date_from),
                    ('date', '<=', payslip.date_to),
                    ('hr_employee_ot_id.state', '=', 'approved')
                ])

                advance_payment_ids = self.env['salary.payment'].search([
                    ('employee_id', '=', payslip.employee_id.id),
                    ('date', '>=', payslip.date_from),
                    ('date', '<=', payslip.date_to),
                    ('state', '=', 'draft'),
                    ('payment_by', '=', 'next_salary')
                ])

                resign_obj = self.env['hr.resignation'].search([
                    ('employee_id', '=', payslip.employee_id.id),
                    ('state', '=', 'approved'),
                    ('approved_revealing_date', '>=', payslip.date_from),
                    ('approved_revealing_date', '<=', payslip.date_to)
                ])

                leave_types = self.env['hr.leave.type'].search([
                    ('unpaid', '=', True)
                ])

                paid_leave_types = self.env['hr.leave.type'].search([
                    ('unpaid', '=', False),
                    ('reimbursement', '=', True)
                ])

                leave_allocation = self.env['hr.leave.allocation'].search([
                    ('employee_id', '=', payslip.employee_id.id),
                    ('holiday_status_id.active', '=', True),
                    ('holiday_status_id.id',
                     'in', paid_leave_types.ids),
                    ('state', '=', 'validate')
                ])

                custom_allocation = self.env['leave.allocation.custom'].search([
                    ('leave_type_id.active', '=', True),
                    ('leave_type_id.id', 'in', paid_leave_types.ids)
                ], limit=1)

                increment_obj = self.env['sal.increase.line'].search([
                    ('contract_id', '=', payslip.contract_id.id)
                ], order='id desc')

                # Update probation information
                payslip.contract_id.update_probation()

                # Calculation of SSF,PF,GRA,INS,CIT,SSFR for contract whose probation ended on month of payslip generation.
                if not payslip.contract_id.is_prob and payslip.tax_hr_lines_ids and payslip.contract_id.act_end_prob_date >= payslip.date_from and payslip.contract_id.act_end_prob_date <= payslip.date_to:

                    # Calculate ssf, pf, gra, ins on prorata on basis of resignation or salary increment on month of payslip generation.
                    self.calculate_previous_values(
                        payslip, resign_obj, increment_obj)

                    # Update tax book information
                    tax_book_id = self.env['hr.tax.info'].browse(
                        payslip.tax_hr_lines_ids.id)
                    if tax_book_id:
                        current_year = str(payslip.date_to.year)

                        # Update the SSF for current month in tax_book_id
                        tax_book_id.tax_hr_id.filtered(
                            lambda l: l.month == payslip.month).cur_ssf = payslip.ssf_previous

                        # Loop for updating Tax Book for the current year
                        for mn in range(int(payslip.month) + 1, 13):
                            filtered_tax_hr_id = tax_book_id.tax_hr_id.filtered(
                                lambda l: l.month == str(mn) and l.year == current_year)
                            filtered_tax_hr_id.act_pf_gra_amt = payslip.contract_id.pf_cmp + \
                                payslip.contract_id.gratuity
                            filtered_tax_hr_id.act_ins = payslip.contract_id.lip
                            filtered_tax_hr_id.cur_ssf = payslip.contract_id.basic_sal * 0.31
                            filtered_tax_hr_id.cur_ssfr = payslip.contract_id.ssfr
                            filtered_tax_hr_id.cur_cit = payslip.contract_id.cit

                        # Loop for updating Tax Book for future years
                        for mn in range(1, 13):
                            filtered_tax_hr_id = tax_book_id.tax_hr_id.filtered(
                                lambda l: l.month == str(mn) and int(l.year) > int(current_year))
                            filtered_tax_hr_id.act_pf_gra_amt = payslip.contract_id.pf_cmp + \
                                payslip.contract_id.gratuity
                            filtered_tax_hr_id.act_ins = payslip.contract_id.lip
                            filtered_tax_hr_id.cur_ssf = payslip.contract_id.basic_sal * 0.31
                            filtered_tax_hr_id.cur_ssfr = payslip.contract_id.ssfr
                            filtered_tax_hr_id.cur_cit = payslip.contract_id.cit

                        # Update tax_book_id amount
                        tax_book_id.update_amount()

                # Check if payslip is for Dashain or not
                if payslip.month != '13':

                    # ========================= For Leave Calculation ========================= #
                    for allocation in leave_allocation:
                        if allocation.holiday_status_id.is_accumulate_leave:
                            accumulated_leave_count += allocation.number_of_hours_display
                        else:
                            allocation_count += allocation.number_of_hours_display

                    # paid leave
                    pk = [ipk.id for ipk in paid_leave_types]
                    all_paid_leaves = self.env['hr.leave'].search([
                        ('employee_id', '=', payslip.employee_id.id),
                        ('holiday_status_id', 'in', pk),
                        ('request_date_to', '<=', payslip.date_to),
                        ('state', '=', 'validate')
                    ])

                    accumulated_leave_taken += sum(
                        leave.number_of_hours_display for leave in all_paid_leaves if leave.holiday_status_id.is_accumulate_leave)
                    paid_absent_hrs += sum(
                        leave.number_of_hours_display for leave in all_paid_leaves if not leave.holiday_status_id.is_accumulate_leave)

                    # unpaid leave
                    k = [ik.id for ik in leave_types]
                    all_leaves = self.env['hr.leave'].search([
                        ('employee_id', '=', payslip.employee_id.id),
                        ('holiday_status_id', 'in', k),
                        ('state', '=', 'validate')
                    ])
                    
                    for leave in all_leaves:
                        if leave.state == 'validate':
                            if leave.request_date_from >= payslip.date_from and leave.request_date_to <= payslip.date_to:
                                absent_hrs += leave.number_of_hours_display
                            elif leave.request_date_from >= payslip.date_from and leave.request_date_from <= payslip.date_to:
                                if leave.request_date_to > payslip.date_to:
                                    daysDiff = (payslip.date_to - leave.request_date_from).days + 1
                                    absent_hrs += max(0, daysDiff * 8)
                            elif leave.request_date_to >= payslip.date_from and leave.request_date_to <= payslip.date_to:
                                if leave.request_date_from < payslip.date_from:
                                    daysDiff = (leave.request_date_to - payslip.date_from).days + 1
                                    absent_hrs += max(0, daysDiff * 8)


                    if resign_obj:
                        payslip.is_resigned = True
                        worked_days_in_month = min(
                            resign_obj.approved_revealing_date.day, 30)
                        payslip.worked_days = worked_days_in_month
                        calender = payslip._get_calendar()
                        resign_absent_hours = (
                            payslip.date_to.day - worked_days_in_month) * (calender.hours_per_day or HOURS_PER_DAY)

                    if payslip.contract_id.date_start >= payslip.date_from and payslip.contract_id.date_start <= payslip.date_to:
                        join_date = payslip.contract_id.date_start
                        start_date = payslip.date_from
                        days_diff = (join_date - start_date).days
                        if days_diff == 30:
                            days_diff -= 1
                        elif days_diff == 31:
                            days_diff -= 2
                        absent_hrs += days_diff * 8

                    total_absent_hrs = absent_hrs + \
                        resign_absent_hours if resign_absent_hours > 0 else absent_hrs
                    payslip.input_line_ids.filtered(
                        lambda l: l.code == 'ABDY').amount = total_absent_hrs

                    # ========================= For Overtime Calculation ========================= #
                    tot_overtime_amt = 0.0
                    if overtime_line_ids:
                        approved_overtimes = [
                            overtms.estimated_hr for overtms in overtime_line_ids if overtms.hr_employee_ot_id.state == 'approved']
                        tot_overtime_hrs = sum(approved_overtimes)

                        sal = payslip.contract_id.wage
                        for line in payslip.contract_id.increase_line_ids:
                            if line.effective_date >= payslip.date_from and line.effective_date <= payslip.date_to:
                                prev_days = min(
                                    line.effective_date.day, 30) - payslip.date_from.day
                                next_days = 30 - \
                                    min(line.effective_date.day, 30) + 1
                                sal = (line.prev_sal / 30 * prev_days) + \
                                    ((payslip.contract_id.wage / 30) * next_days)

                        tot_overtime_amt = ((sal / 30) / 8) * \
                            1.5 * tot_overtime_hrs
                        payslip.input_line_ids.filtered(
                            lambda l: l.code == 'OTS').amount = tot_overtime_amt

                    # ========================= For Overtime Calculation ========================= #
                    tot_advance_amt = sum(
                        adv.amount for adv in advance_payment_ids if adv.adv_sal_req_id.state == 'approved')
                    for adv in advance_payment_ids:
                        if adv.adv_sal_req_id.state == 'approved':
                            adv.payslip_id = payslip.id
                            adv.state = 'deducted'
                            adv.adv_sal_req_id._compute_remaining_amount()
                            if adv.adv_sal_req_id.remaining_bal == 0.0:
                                adv.adv_sal_req_id.sudo().write({
                                    'state': 'paid',
                                })

                    payslip.input_line_ids.filtered(
                        lambda l: l.code == 'SAR').amount = tot_advance_amt

                    # ========================= For Leave Reimbursement and Adjustment Calculation ========================= #
                    if resign_obj:
                        allocation = 0.0

                        if leave_allocation and custom_allocation:
                            alloc_days = custom_allocation.custom_date_ids.filtered(
                                lambda l: int(l.month) == int(resign_obj.approved_revealing_date.month) and int(l.day_from) <= int(resign_obj.approved_revealing_date.day) and int(l.day_to) >= int(resign_obj.approved_revealing_date.day)).number_of_alloc_day
                            allocation = (allocation_count / 8) + \
                                0.5 - alloc_days

                        remaining_paid_leave = (
                            (allocation * 8 - paid_absent_hrs +
                             (accumulated_leave_count - accumulated_leave_taken))
                            if allocation != 0.0
                            else (allocation_count / 12 * float(payslip.month) - paid_absent_hrs + (accumulated_leave_count - accumulated_leave_taken))
                        )

                        # basic_sal_or_wage = payslip.contract_id.basic_sal if payslip.worked_days > 15 else payslip.contract_id.wage
                        basic_sal_or_wage = payslip.contract_id.basic_sal

                        if remaining_paid_leave < 0:
                            payslip.input_line_ids.filtered(lambda l: l.code == 'LADJ').amount = -(
                                remaining_paid_leave * (basic_sal_or_wage / 30) / 8)
                            payslip.input_line_ids.filtered(
                                lambda l: l.code == 'LEAVE').amount = 0.0
                        else:
                            payslip.input_line_ids.filtered(lambda l: l.code == 'LEAVE').amount = (
                                remaining_paid_leave * (basic_sal_or_wage / 30) / 8)
                            payslip.input_line_ids.filtered(
                                lambda l: l.code == 'LADJ').amount = 0.0

                    payslip.input_line_ids.filtered(
                        lambda l: l.code == 'SSFR').amount = (payslip.contract_id.ssfr)
                    payslip.input_line_ids.filtered(
                        lambda l: l.code == 'CIT').amount = (payslip.contract_id.cit)

                    today = payslip.date_to
                    prev_date = today.replace(day=1) - timedelta(days=1)
                    years = today.year - payslip.contract_id.date_start.year
                    if today.month < payslip.contract_id.date_start.month or (today.month == payslip.contract_id.date_start.month and today.day < payslip.contract_id.date_start.day):
                        years -= 1
                    if years > 0:
                        sal = payslip.contract_id.basic_sal

                        for line in payslip.contract_id.increase_line_ids.filtered(lambda l: l.effective_date >= payslip.date_from and l.effective_date <= payslip.date_to):
                            if line.effective_date >= payslip.date_from and line.effective_date <= payslip.date_to:
                                prev_days = min(
                                    line.effective_date.day, 30) - min(payslip.date_from.day, 30)
                                next_days = 30 - \
                                    min(line.effective_date.day, 30) + 1
                                sal = ((line.prev_sal * 0.65) / 30 * prev_days) + \
                                    ((payslip.contract_id.basic_sal / 30) * next_days)

                        grade = ((sal * 0.01) * years) / 30 * payslip.worked_days if resign_obj and resign_obj.approved_revealing_date.month == int(
                            payslip.month) else (sal * 0.01) * years

                        payslip.input_line_ids.filtered(
                            lambda l: l.code == 'GRADE').amount = grade if payslip.month != '13' else 0.0

                        # long Term Incentive For Resigned Employee
                        if resign_obj and resign_obj.approved_revealing_date.month == today.month:
                            if payslip.month == '1' or payslip.month == '4' or payslip.month == '7' or payslip.month == '10':
                                days = min(
                                    payslip.contract_id.date_start.day, 30) - 1
                                if years >= 3 and years < 5:
                                    if years == 3:
                                        if payslip.contract_id.date_start.month == today.month:
                                            if payslip.contract_id.date_start.day <= resign_obj.approved_revealing_date.day:
                                                day = min(resign_obj.approved_revealing_date.day, 30) - \
                                                    min(payslip.contract_id.date_start.day, 30) + 1
                                                payslip.input_line_ids.filtered(
                                                    lambda l: l.code == 'LONG').amount = 4000/30 * day
                                            else:
                                                payslip.input_line_ids.filtered(
                                                    lambda l: l.code == 'LONG').amount = 4000/30 * min(resign_obj.approved_revealing_date.day, 30)
                                        else:
                                            payslip.input_line_ids.filtered(
                                                lambda l: l.code == 'LONG').amount = 4000/30 * min(resign_obj.approved_revealing_date.day, 30)

                                    else:
                                        payslip.input_line_ids.filtered(
                                            lambda l: l.code == 'LONG').amount = 4000/30 * min(resign_obj.approved_revealing_date.day, 30)

                                elif years >= 5 and years < 10:
                                    if years == 5:
                                        if payslip.contract_id.date_start.month == today.month:
                                            if payslip.contract_id.date_start.day <= resign_obj.approved_revealing_date.day:
                                                day = min(resign_obj.approved_revealing_date.day, 30) - \
                                                    min(payslip.contract_id.date_start.day, 30) + 1
                                                payslip.input_line_ids.filtered(
                                                    lambda l: l.code == 'LONG').amount = 4000/30 * days + 5000/30 * day
                                            else:
                                                payslip.input_line_ids.filtered(
                                                    lambda l: l.code == 'LONG').amount = 4000/30 * min(resign_obj.approved_revealing_date.day, 30)
                                        else:
                                            payslip.input_line_ids.filtered(
                                                lambda l: l.code == 'LONG').amount = 5000/30 * min(resign_obj.approved_revealing_date.day, 30)

                                    else:
                                        payslip.input_line_ids.filtered(
                                            lambda l: l.code == 'LONG').amount = 5000/30 * min(resign_obj.approved_revealing_date.day, 30)

                                elif years >= 10:
                                    if years == 10:
                                        if payslip.contract_id.date_start.month == today.month:
                                            if payslip.contract_id.date_start.day <= resign_obj.approved_revealing_date.day:
                                                day = min(resign_obj.approved_revealing_date.day, 30) - \
                                                    min(payslip.contract_id.date_start.day, 30) + 1
                                                payslip.input_line_ids.filtered(
                                                    lambda l: l.code == 'LONG').amount = 5000/30 * days + 10000/30 * day
                                            else:
                                                payslip.input_line_ids.filtered(
                                                    lambda l: l.code == 'LONG').amount = 5000/30 * min(resign_obj.approved_revealing_date.day, 30)
                                        else:
                                            payslip.input_line_ids.filtered(
                                                lambda l: l.code == 'LONG').amount = 10000/30 * min(resign_obj.approved_revealing_date.day, 30)

                                    else:
                                        payslip.input_line_ids.filtered(
                                            lambda l: l.code == 'LONG').amount = 10000/30 * min(resign_obj.approved_revealing_date.day, 30)

                            elif payslip.month == '2' or payslip.month == '5' or payslip.month == '8' or payslip.month == '11':
                                prev_month = prev_date.month
                                days = min(
                                    payslip.contract_id.date_start.day, 30) - 1
                                if years >= 3 and years < 5:
                                    if years == 3:
                                        if payslip.contract_id.date_start.month == prev_month:
                                            payslip.input_line_ids.filtered(lambda l: l.code == 'LONG').amount = 4000/30 * (
                                                30 - days) + 4000/30 * min(resign_obj.approved_revealing_date.day, 30)
                                        elif payslip.contract_id.date_start.month == today.month:
                                            if payslip.contract_id.date_start.day <= resign_obj.approved_revealing_date.day:
                                                day = min(resign_obj.approved_revealing_date.day, 30) - \
                                                    min(payslip.contract_id.date_start.day, 30) + 1
                                                payslip.input_line_ids.filtered(
                                                    lambda l: l.code == 'LONG').amount = 4000/30 * day
                                        else:
                                            payslip.input_line_ids.filtered(
                                                lambda l: l.code == 'LONG').amount = 4000 + 4000/30 * min(resign_obj.approved_revealing_date.day, 30)

                                    else:
                                        payslip.input_line_ids.filtered(
                                            lambda l: l.code == 'LONG').amount = 4000 + 4000/30 * min(resign_obj.approved_revealing_date.day, 30)

                                elif years >= 5 and years < 10:
                                    if years == 5:
                                        if payslip.contract_id.date_start.month == prev_month:
                                            payslip.input_line_ids.filtered(lambda l: l.code == 'LONG').amount = 4000/30 * days + 5000/30 * (
                                                30 - days) + 5000/30 * min(resign_obj.approved_revealing_date.day, 30)
                                        elif payslip.contract_id.date_start.month == today.month:
                                            if payslip.contract_id.date_start.day <= resign_obj.approved_revealing_date.day:
                                                day = min(resign_obj.approved_revealing_date.day, 30) - \
                                                    min(payslip.contract_id.date_start.day, 30) + 1
                                                payslip.input_line_ids.filtered(
                                                    lambda l: l.code == 'LONG').amount = 4000 + 4000/30 * days + 5000/30 * day
                                            else:
                                                payslip.input_line_ids.filtered(
                                                    lambda l: l.code == 'LONG').amount = 4000 + 5000/30 * min(resign_obj.approved_revealing_date.day, 30)
                                        else:
                                            payslip.input_line_ids.filtered(
                                                lambda l: l.code == 'LONG').amount = 5000 + 5000/30 * min(resign_obj.approved_revealing_date.day, 30)

                                    else:
                                        payslip.input_line_ids.filtered(
                                            lambda l: l.code == 'LONG').amount = 5000 + 5000/30 * min(resign_obj.approved_revealing_date.day, 30)

                                elif years >= 10:
                                    if years == 10:
                                        if payslip.contract_id.date_start.month == prev_month:
                                            payslip.input_line_ids.filtered(lambda l: l.code == 'LONG').amount = 5000/30 * days + 10000/30 * (
                                                30 - days) + 10000/30 * min(resign_obj.approved_revealing_date.day, 30)
                                        elif payslip.contract_id.date_start.month == today.month:
                                            if payslip.contract_id.date_start.day <= resign_obj.approved_revealing_date.day:
                                                day = min(resign_obj.approved_revealing_date.day, 30) - \
                                                    min(payslip.contract_id.date_start.day, 30) + 1
                                                payslip.input_line_ids.filtered(
                                                    lambda l: l.code == 'LONG').amount = 5000 + 5000/30 * days + 10000/30 * day
                                            else:
                                                payslip.input_line_ids.filtered(
                                                    lambda l: l.code == 'LONG').amount = 5000 + 10000/30 * min(resign_obj.approved_revealing_date.day, 30)
                                        else:
                                            payslip.input_line_ids.filtered(
                                                lambda l: l.code == 'LONG').amount = 10000 + 10000/30 * min(resign_obj.approved_revealing_date.day, 30)

                                    else:
                                        payslip.input_line_ids.filtered(
                                            lambda l: l.code == 'LONG').amount = 10000 + 10000/30 * min(resign_obj.approved_revealing_date.day, 30)

                        # long Term Incentive
                        if payslip.month == '3' or payslip.month == '6' or payslip.month == '9' or payslip.month == '12':
                            prev_month = prev_date.month
                            prev_prev_month = (
                                today - relativedelta(months=2)).month
                            days = min(
                                payslip.contract_id.date_start.day, 30) - 1
                            if years >= 3 and years < 5:
                                # for resigned employee
                                if resign_obj and resign_obj.approved_revealing_date.month == today.month:
                                    if years == 3:
                                        if payslip.contract_id.date_start.month == prev_prev_month:
                                            payslip.input_line_ids.filtered(lambda l: l.code == 'LONG').amount = 4000/30 * (
                                                30 - days) + 4000 + 4000/30 * min(resign_obj.approved_revealing_date.day, 30)
                                        elif payslip.contract_id.date_start.month == prev_month:
                                            payslip.input_line_ids.filtered(lambda l: l.code == 'LONG').amount = 4000/30 * (
                                                30 - days) + 4000/30 * min(resign_obj.approved_revealing_date.day, 30)
                                        elif payslip.contract_id.date_start.month == today.month:
                                            if payslip.contract_id.date_start.day <= resign_obj.approved_revealing_date.day:
                                                day = min(
                                                    resign_obj.approved_revealing_date.day, 30) - payslip.contract_id.date_start.day + 1
                                                payslip.input_line_ids.filtered(
                                                    lambda l: l.code == 'LONG').amount = 4000/30 * day
                                        else:
                                            payslip.input_line_ids.filtered(
                                                lambda l: l.code == 'LONG').amount = 8000 + 4000/30 * min(resign_obj.approved_revealing_date.day, 30)

                                    else:
                                        payslip.input_line_ids.filtered(
                                            lambda l: l.code == 'LONG').amount = 8000 + 4000/30 * min(resign_obj.approved_revealing_date.day, 30)

                                else:
                                    if years == 3:
                                        if payslip.contract_id.date_start.month == prev_prev_month:
                                            payslip.input_line_ids.filtered(
                                                lambda l: l.code == 'LONG').amount = 4000/30 * (30 - days) + 8000
                                        elif payslip.contract_id.date_start.month == prev_month:
                                            payslip.input_line_ids.filtered(
                                                lambda l: l.code == 'LONG').amount = 4000/30 * (30 - days) + 4000
                                        elif payslip.contract_id.date_start.month == today.month:
                                            payslip.input_line_ids.filtered(
                                                lambda l: l.code == 'LONG').amount = 4000/30 * (30 - days)
                                        else:
                                            payslip.input_line_ids.filtered(
                                                lambda l: l.code == 'LONG').amount = 12000
                                    else:
                                        payslip.input_line_ids.filtered(
                                            lambda l: l.code == 'LONG').amount = 12000

                            elif years >= 5 and years < 10:

                                # for resigned employee
                                if resign_obj and resign_obj.approved_revealing_date.month == today.month:
                                    if years == 5:
                                        if payslip.contract_id.date_start.month == prev_prev_month:
                                            payslip.input_line_ids.filtered(lambda l: l.code == 'LONG').amount = 4000/30 * days + 5000/30 * (
                                                30 - days) + 5000 + 5000/30 * min(resign_obj.approved_revealing_date.day, 30)
                                        elif payslip.contract_id.date_start.month == prev_month:
                                            payslip.input_line_ids.filtered(lambda l: l.code == 'LONG').amount = 4000 + 4000/30 * days + 5000/30 * (
                                                30 - days) + 5000/30 * min(resign_obj.approved_revealing_date.day, 30)
                                        elif payslip.contract_id.date_start.month == today.month:
                                            if payslip.contract_id.date_start.day <= resign_obj.approved_revealing_date.day:
                                                day = min(resign_obj.approved_revealing_date.day, 30) - \
                                                    min(payslip.contract_id.date_start.day, 30) + 1
                                                payslip.input_line_ids.filtered(
                                                    lambda l: l.code == 'LONG').amount = 8000 + 4000/30 * days + 5000/30 * day
                                            else:
                                                payslip.input_line_ids.filtered(
                                                    lambda l: l.code == 'LONG').amount = 8000 + 4000/30 * min(resign_obj.approved_revealing_date.day, 30)
                                        else:
                                            payslip.input_line_ids.filtered(
                                                lambda l: l.code == 'LONG').amount = 10000 + 5000/30 * min(resign_obj.approved_revealing_date.day, 30)

                                    else:
                                        payslip.input_line_ids.filtered(
                                            lambda l: l.code == 'LONG').amount = 10000 + 5000/30 * min(resign_obj.approved_revealing_date.day, 30)

                                else:
                                    if years == 5:
                                        if payslip.contract_id.date_start.month == prev_prev_month:
                                            payslip.input_line_ids.filtered(
                                                lambda l: l.code == 'LONG').amount = 4000/30 * days + 5000/30 * (30 - days) + 10000
                                        elif payslip.contract_id.date_start.month == prev_month:
                                            payslip.input_line_ids.filtered(
                                                lambda l: l.code == 'LONG').amount = 4000 + 4000/30 * days + 5000/30 * (30 - days) + 5000
                                        elif payslip.contract_id.date_start.month == today.month:
                                            payslip.input_line_ids.filtered(
                                                lambda l: l.code == 'LONG').amount = 8000 + 4000/30 * days + 5000/30 * (30 - days)
                                        else:
                                            payslip.input_line_ids.filtered(
                                                lambda l: l.code == 'LONG').amount = 15000
                                    else:
                                        payslip.input_line_ids.filtered(
                                            lambda l: l.code == 'LONG').amount = 15000

                            elif years >= 10:

                                # for resigned employee
                                if resign_obj and resign_obj.approved_revealing_date.month == today.month:
                                    if years == 10:
                                        if payslip.contract_id.date_start.month == prev_prev_month:
                                            payslip.input_line_ids.filtered(lambda l: l.code == 'LONG').amount = 5000/30 * days + 10000/30 * (
                                                30 - days) + 10000 + 10000/30 * min(resign_obj.approved_revealing_date.day, 30)
                                        elif payslip.contract_id.date_start.month == prev_month:
                                            payslip.input_line_ids.filtered(lambda l: l.code == 'LONG').amount = 5000 + 5000/30 * days + 10000/30 * (
                                                30 - days) + 10000/30 * min(resign_obj.approved_revealing_date.day, 30)
                                        elif payslip.contract_id.date_start.month == today.month:
                                            if payslip.contract_id.date_start.day <= resign_obj.approved_revealing_date.day:
                                                day = min(resign_obj.approved_revealing_date.day, 30) - \
                                                    min(payslip.contract_id.date_start.day, 30) + 1
                                                payslip.input_line_ids.filtered(
                                                    lambda l: l.code == 'LONG').amount = 10000 + 5000/30 * days + 10000/30 * day
                                            else:
                                                payslip.input_line_ids.filtered(
                                                    lambda l: l.code == 'LONG').amount = 10000 + 5000/30 * min(resign_obj.approved_revealing_date.day, 30)
                                        else:
                                            payslip.input_line_ids.filtered(
                                                lambda l: l.code == 'LONG').amount = 20000 + 10000/30 * min(resign_obj.approved_revealing_date.day, 30)

                                    else:
                                        payslip.input_line_ids.filtered(
                                            lambda l: l.code == 'LONG').amount = 20000 + 10000/30 * min(resign_obj.approved_revealing_date.day, 30)
                                else:
                                    if years == 10:
                                        if payslip.contract_id.date_start.month == prev_prev_month:
                                            payslip.input_line_ids.filtered(
                                                lambda l: l.code == 'LONG').amount = 5000/30 * days + 10000/30 * (30 - days) + 20000
                                        elif payslip.contract_id.date_start.month == prev_month:
                                            payslip.input_line_ids.filtered(
                                                lambda l: l.code == 'LONG').amount = 5000 + 5000/30 * days + 10000/30 * (30 - days) + 10000
                                        elif payslip.contract_id.date_start.month == today.month:
                                            payslip.input_line_ids.filtered(
                                                lambda l: l.code == 'LONG').amount = 10000 + 5000/30 * days + 10000/30 * (30 - days)
                                        else:
                                            payslip.input_line_ids.filtered(
                                                lambda l: l.code == 'LONG').amount = 30000
                                    else:
                                        payslip.input_line_ids.filtered(
                                            lambda l: l.code == 'LONG').amount = 30000

                    # for Performance Incentive
                    if payslip.month == '4' or payslip.month == '7' or payslip.month == '10' or payslip.month == '1':

                        if resign_obj and resign_obj.approved_revealing_date.month == prev_date.month and resign_obj.approved_revealing_date.day != datetime(prev_date.year, prev_date.month, calendar.mdays[prev_date.month]).day:
                            payslip.input_line_ids.filtered(
                                lambda l: l.code == 'PERFOR').amount = 0.0

                        elif resign_obj and resign_obj.approved_revealing_date.month == prev_date.month and resign_obj.approved_revealing_date.day == datetime(prev_date.year, prev_date.month, calendar.mdays[prev_date.month]).day:

                            if payslip.contract_id.date_start.year == prev_date.year and ((payslip.contract_id.date_start.month == (prev_date.month - 2) and payslip.contract_id.date_start.day > 1) or (payslip.contract_id.date_start.month > (prev_date.month - 2))):
                                days = 0

                            else:
                                days = 90

                            prev_days = 0
                            job_obj = self.env['position.history'].sudo().search(
                                [('employee_id', '=', payslip.employee_id.id)], order='updated_date desc')
                            if job_obj and job_obj[0].previous_value and job_obj[0].updated_date >= (today.replace(day=1) - relativedelta(months=3)) and job_obj[0].updated_date < today.replace(day=1):
                                if job_obj[0].updated_date.month == (prev_date.month - 2):
                                    prev_days = min(
                                        job_obj[0].updated_date.day, 30) - 1
                                elif job_obj[0].updated_date.month == (prev_date.month - 1):
                                    if payslip.contract_id.date_start.year == prev_date.year and payslip.contract_id.date_start.month == (prev_date.month - 2):
                                        prev_days = (31 - min(payslip.contract_id.date_start.day, 30)) + min(
                                            job_obj[0].updated_date.day, 30) - 1
                                    elif payslip.contract_id.date_start.year == prev_date.year and payslip.contract_id.date_start.month == (prev_date.month - 1):
                                        prev_days = min(
                                            job_obj[0].updated_date.day, 30) - 1
                                    else:
                                        prev_days = 30 + \
                                            min(job_obj[0].updated_date.day, 30) - 1
                                elif job_obj[0].updated_date.month == (prev_date.month):
                                    if payslip.contract_id.date_start.year == prev_date.year and payslip.contract_id.date_start.month == (prev_date.month - 2):
                                        prev_days = (31 - min(payslip.contract_id.date_start.day, 30)
                                                     ) + 30 + min(job_obj[0].updated_date.day, 30) - 1
                                    elif payslip.contract_id.date_start.year == prev_date.year and payslip.contract_id.date_start.month == (prev_date.month - 1):
                                        prev_days = (31 - min(payslip.contract_id.date_start.day, 30)) + min(
                                            job_obj[0].updated_date.day, 30) - 1
                                    else:
                                        prev_days = 60 + \
                                            min(job_obj[0].updated_date.day, 30) - 1

                                if payslip.pb_type == '1':
                                    payslip.input_line_ids.filtered(lambda l: l.code == 'PERFOR').amount = (
                                        job_obj[0].previous_value.thres_amt/90) * prev_days + (job_obj[0].current_value.thres_amt/90) * (days - prev_days)

                                if payslip.pb_type == '2':
                                    payslip.input_line_ids.filtered(lambda l: l.code == 'PERFOR').amount = (
                                        job_obj[0].previous_value.target_amt/90) * prev_days + (job_obj[0].current_value.target_amt/90) * (days - prev_days)

                                if payslip.pb_type == '3':
                                    payslip.input_line_ids.filtered(lambda l: l.code == 'PERFOR').amount = (
                                        job_obj[0].previous_value.stretch_amt/90) * prev_days + (job_obj[0].current_value.stretch_amt/90) * (days - prev_days)

                            else:
                                if payslip.pb_type == '1':
                                    payslip.input_line_ids.filtered(lambda l: l.code == 'PERFOR').amount = (
                                        payslip.contract_id.job_id.thres_amt/90) * days

                                if payslip.pb_type == '2':
                                    payslip.input_line_ids.filtered(lambda l: l.code == 'PERFOR').amount = (
                                        payslip.contract_id.job_id.target_amt/90) * days

                                if payslip.pb_type == '3':
                                    payslip.input_line_ids.filtered(lambda l: l.code == 'PERFOR').amount = (
                                        payslip.contract_id.job_id.stretch_amt/90) * days

                        else:

                            if payslip.contract_id.date_start.year == prev_date.year and payslip.contract_id.date_start.month == (prev_date.month - 2):
                                days = (
                                    31 - min(payslip.contract_id.date_start.day, 30)) + 30 + 30
                            elif payslip.contract_id.date_start.year == prev_date.year and payslip.contract_id.date_start.month == (prev_date.month - 1):
                                days = 0 + \
                                    (31 - min(payslip.contract_id.date_start.day, 30)) + 30
                            elif payslip.contract_id.date_start.year == prev_date.year and payslip.contract_id.date_start.month == prev_date.month:
                                days = (31 - min(payslip.contract_id.date_start.day, 30))
                            elif payslip.contract_id.date_start.year == today.year and payslip.contract_id.date_start.month == today.month:
                                days = 0
                            else:
                                days = 90

                            prev_days = 0
                            job_obj = self.env['position.history'].sudo().search(
                                [('employee_id', '=', payslip.employee_id.id)], order='updated_date desc')
                            if job_obj and job_obj[0].previous_value and job_obj[0].updated_date >= (today.replace(day=1) - relativedelta(months=3)) and job_obj[0].updated_date < today.replace(day=1):
                                if job_obj[0].updated_date.month == (prev_date.month - 2):
                                    prev_days = min(
                                        job_obj[0].updated_date.day, 30) - 1
                                elif job_obj[0].updated_date.month == (prev_date.month - 1):
                                    if payslip.contract_id.date_start.year == prev_date.year and payslip.contract_id.date_start.month == (prev_date.month - 2):
                                        prev_days = (31 - min(payslip.contract_id.date_start.day, 30)) + min(
                                            job_obj[0].updated_date.day, 30) - 1
                                    elif payslip.contract_id.date_start.year == prev_date.year and payslip.contract_id.date_start.month == (prev_date.month - 1):
                                        prev_days = min(
                                            job_obj[0].updated_date.day, 30) - 1
                                    else:
                                        prev_days = 30 + \
                                            min(job_obj[0].updated_date.day, 30) - 1
                                elif job_obj[0].updated_date.month == (prev_date.month):
                                    if payslip.contract_id.date_start.year == prev_date.year and payslip.contract_id.date_start.month == (prev_date.month - 2):
                                        prev_days = (31 - min(payslip.contract_id.date_start.day, 30)
                                                     ) + 30 + min(job_obj[0].updated_date.day, 30) - 1
                                    elif payslip.contract_id.date_start.year == prev_date.year and payslip.contract_id.date_start.month == (prev_date.month - 1):
                                        prev_days = (31 - min(payslip.contract_id.date_start.day, 30)) + min(
                                            job_obj[0].updated_date.day, 30) - 1
                                    else:
                                        prev_days = 60 + \
                                            min(job_obj[0].updated_date.day, 30) - 1

                                if payslip.pb_type == '1':
                                    payslip.input_line_ids.filtered(lambda l: l.code == 'PERFOR').amount = (
                                        job_obj[0].previous_value.thres_amt/90) * prev_days + (job_obj[0].current_value.thres_amt/90) * (days - prev_days)

                                if payslip.pb_type == '2':
                                    payslip.input_line_ids.filtered(lambda l: l.code == 'PERFOR').amount = (
                                        job_obj[0].previous_value.target_amt/90) * prev_days + (job_obj[0].current_value.target_amt/90) * (days - prev_days)

                                if payslip.pb_type == '3':
                                    payslip.input_line_ids.filtered(lambda l: l.code == 'PERFOR').amount = (
                                        job_obj[0].previous_value.stretch_amt/90) * prev_days + (job_obj[0].current_value.stretch_amt/90) * (days - prev_days)

                            elif job_obj and job_obj[0].previous_value and job_obj[0].updated_date.year >= today.year and job_obj[0].updated_date.month >= today.month:
                                if payslip.pb_type == '1':
                                    payslip.input_line_ids.filtered(lambda l: l.code == 'PERFOR').amount = (
                                        job_obj[0].previous_value.thres_amt/90) * days

                                if payslip.pb_type == '2':
                                    payslip.input_line_ids.filtered(lambda l: l.code == 'PERFOR').amount = (
                                        job_obj[0].previous_value.target_amt/90) * days

                                if payslip.pb_type == '3':
                                    payslip.input_line_ids.filtered(lambda l: l.code == 'PERFOR').amount = (
                                        job_obj[0].previous_value.stretch_amt/90) * days

                            else:
                                if payslip.pb_type == '1':
                                    payslip.input_line_ids.filtered(lambda l: l.code == 'PERFOR').amount = (
                                        payslip.contract_id.job_id.thres_amt/90) * days

                                if payslip.pb_type == '2':
                                    payslip.input_line_ids.filtered(lambda l: l.code == 'PERFOR').amount = (
                                        payslip.contract_id.job_id.target_amt/90) * days

                                if payslip.pb_type == '3':
                                    payslip.input_line_ids.filtered(lambda l: l.code == 'PERFOR').amount = (
                                        payslip.contract_id.job_id.stretch_amt/90) * days

    def action_calc_tax(self):
        """ Calculates tax based on Tax Book
        """
        found = False

        resign_obj = self.env['hr.resignation'].search(
            [('employee_id', '=', self.employee_id.id), ('state', '=', 'approved')])
        payslip = self.env['hr.payslip'].browse(self.id)
        tx_info = self.env['hr.tax.info'].browse(self.tax_hr_lines_ids.id)

        if payslip and not payslip.is_locked:

            tx_info.cur_year = str(payslip.date_to.year)
            tx_info.cur_month = payslip.month

            if payslip.payslip_count > 0:
                TAX_SAL = payslip.line_ids.filtered(
                    lambda l: l.salary_rule_id.sal_rule_type == 'is_taxable_salary').amount
                PF_SAL = payslip.line_ids.filtered(
                    lambda l: l.salary_rule_id.sal_rule_type == 'is_pf').amount
                GRA_SAL = payslip.line_ids.filtered(
                    lambda l: l.salary_rule_id.sal_rule_type == 'is_gra').amount
                VAR_INC = payslip.line_ids.filtered(
                    lambda l: l.salary_rule_id.sal_rule_type == 'is_var_income').amount
                CIT = payslip.line_ids.filtered(
                    lambda l: l.salary_rule_id.sal_rule_type == 'is_cit').amount
                SSF = payslip.line_ids.filtered(
                    lambda l: l.salary_rule_id.sal_rule_type == 'is_ssf').amount
                SSFR = payslip.line_ids.filtered(
                    lambda l: l.salary_rule_id.sal_rule_type == 'is_ssfr').amount
                INSUR = payslip.line_ids.filtered(
                    lambda l: l.salary_rule_id.sal_rule_type == 'is_insurance').amount
                FA = payslip.line_ids.filtered(
                    lambda l: l.salary_rule_id.sal_rule_type == 'is_fa').amount
                SBT = payslip.line_ids.filtered(
                    lambda l: l.code == 'SBT').amount
                TADJ = payslip.line_ids.filtered(
                    lambda l: l.salary_rule_id.sal_rule_type == 'is_tds_adj').amount

                if TAX_SAL >= 0:

                    # *********** TOdo Festival allowance *****************
                    if payslip.month == '13':
                        dashain_line = payslip.tax_hr_lines_ids.tax_hr_id.filtered(
                            lambda l: l.month == '13')
                        if not dashain_line:
                            days = (payslip.date_to -
                                    payslip.contract_id.date_start).days
                            if days >= 180:
                                amount = (payslip.contract_id.wage)

                            elif days < 180:
                                amount = (payslip.contract_id.wage/180) * days

                            data_dashain = {
                                'year': str(payslip.date_to.year),
                                'month': payslip.month,
                                'th_sal': payslip.contract_id.wage,
                                'act_sal': amount,
                                'sal_before_tax': amount,
                                'act_pf_gra_amt': 0.0,
                                'act_ins': 0.0,
                                'cur_ssf': 0.0,
                                'cur_cit': 0.0,
                                'tax_info_id': payslip.tax_hr_lines_ids.id,
                            }
                            dashain_line = self.env['hr.tax.line'].create(
                                data_dashain)
                        else:
                            if dashain_line.state == 'draft':
                                dashain_line.act_sal = TAX_SAL
                                dashain_line.sal_before_tax = SBT

                        tx_info.update_amount()

                    for line in payslip.tax_hr_lines_ids.tax_hr_id:
                        if line.month == payslip.month:
                            if line.state == 'draft':
                                line.act_sal = TAX_SAL
                                line.var_inc = VAR_INC
                                line.cur_cit = CIT
                                line.cur_ssf = SSF
                                line.cur_ssfr = SSFR
                                line.act_pf_gra_amt = PF_SAL + GRA_SAL
                                line.act_ins = INSUR
                                line.sal_before_tax = SBT
                    if resign_obj:
                        for line in payslip.tax_hr_lines_ids.tax_hr_id:
                            if (resign_obj.approved_revealing_date.year == int(line.year) and resign_obj.approved_revealing_date.month < int(line.month)) or (resign_obj.approved_revealing_date.year < int(line.year)) and line.state == 'draft':
                                line.act_sal = 0.0
                                line.var_inc = 0.0
                                line.cur_ssf = 0.0
                                line.cur_cit = 0.0
                                line.cur_ssfr = 0.0
                                line.act_pf_gra_amt = 0.0
                                line.act_ins = 0.0
                                line.sal_before_tax = 0.0

                    TdsAdjust = self.env['hr.tds.adjust'].search([('year', '=', tx_info.cur_year), (
                        'month', '=', tx_info.cur_month), ('tax_line_id', '=', payslip.tax_hr_lines_ids.id)])
                    if TdsAdjust:
                        TdsAdjust.write({
                            'tds_adj': TADJ,
                        })
                    else:
                        self.env['hr.tds.adjust'].create({
                            'year': tx_info.cur_year,
                            'month': tx_info.cur_month,
                            'tds_adj': TADJ,
                            'tax_line_id': payslip.tax_hr_lines_ids.id,
                        })

                    payslip.tax_hr_lines_ids.cur_var_amt = VAR_INC
                    tx_info.update_amount()
                    tx_info.calc_tax()
                    tx_info.calc_tax_paid()
                    found = True
                    TX_AMNT = tx_info.tm_tds
                    TX_SSF = tx_info.tm_sst
                else:
                    raise UserError(
                        _("No TXA Salary rule is Found. Please Check."))

            if found == True:
                if payslip.month == '13':
                    if payslip.contract_id.is_prob:
                        payslip.input_line_ids.filtered(
                            lambda l: l.code == 'SST').amount = TX_SSF
                    else:
                        payslip.input_line_ids.filtered(
                            lambda l: l.code == 'TDS').amount = 0.0
                        payslip.input_line_ids.filtered(
                            lambda l: l.code == 'SST').amount = 0.0
                else:
                    payslip.input_line_ids.filtered(
                        lambda l: l.code == 'TDS').amount = TX_AMNT
                    payslip.input_line_ids.filtered(
                        lambda l: l.code == 'SST').amount = TX_SSF

                payslip.compute_sheet()
            else:
                raise UserError(_("Please Check TaxBook Configuration."))


class PayrollInheritRun(models.Model):
    _inherit = 'hr.payslip.run'

    month = fields.Selection(
        [('1', 'Janurary'),
         ('2', 'Feburary'),
         ('3', 'March'),
         ('4', 'April'),
         ('5', 'May'),
         ('6', 'June'),
         ('7', 'July'),
         ('8', 'August'),
         ('9', 'September'),
         ('10', 'October'),
         ('11', 'November'),
         ('12', 'December'),
         ('13', 'Dashain')
         ], string="Month", states={'draft': [('readonly', False)]}, track_visibility='onchange', required=True)

    pb_type = fields.Selection(
        [('1', 'Threshold 90%'),
         ('2', 'Target 100%'),
            ('3', 'Stretch 115%'),
         ], string="PB Type", states={'draft': [('readonly', False)]}, track_visibility='onchange')

    @api.onchange('month')
    def onchange_month(self):
        for rec in self:
            if rec.month and rec.month != '13':
                yr = datetime.now().year
                rec.date_start = date(yr, int(rec.month), 1)
                rec.date_end = self.last_day_of_month(
                    date(yr, int(rec.month), 1))

    def last_day_of_month(self, any_day):
        # Get close to the end of the month for any day, and add 4 days 'over'
        next_month = any_day.replace(day=28) + timedelta(days=4)
        # Subtract the number of remaining 'overage' days to get the last day of the current month,
        # or programmatically, the previous day of the first of next month
        return next_month - timedelta(days=next_month.day)


class HrPayslipEmployeesInherit(models.TransientModel):
    _inherit = 'hr.payslip.employees'

    def compute_sheet(self):
        payslips = self.env['hr.payslip']
        [data] = self.read()
        active_id = self.env.context.get('active_id')
        if active_id:
            [run_data] = self.env['hr.payslip.run'].browse(active_id).read(
                ['date_start', 'date_end', 'credit_note', 'month', 'pb_type'])
        from_date = run_data.get('date_start')
        to_date = run_data.get('date_end')
        month_obj = run_data.get('month')
        if not data['employee_ids']:
            raise UserError(
                _("You must select employee(s) to generate payslip(s)."))
        for employee in self.env['hr.employee'].browse(data['employee_ids']):
            slip_data = self.env['hr.payslip'].onchange_employee_id(
                from_date, to_date, employee.id, contract_id=False, month=month_obj)
            tx_bk_id = self.env['hr.tax.info'].search([('employee_id', '=', employee.id), (
                'state', '!=', 'done'), ('contract_id', '=', slip_data['value'].get('contract_id'))], limit=1).id
            if not slip_data['value'].get('contract_id'):
                raise UserError(
                    _("No Running Contract Found for %s for given period!!") % employee.name)
            if not tx_bk_id:
                raise UserError(
                    _("No Related TaxBook Found for %s") % employee.name)
            res = {
                'employee_id': employee.id,
                'name': slip_data['value'].get('name'),
                'struct_id': slip_data['value'].get('struct_id'),
                'contract_id': slip_data['value'].get('contract_id'),
                'payslip_run_id': active_id,
                'input_line_ids': [(0, 0, x) for x in slip_data['value'].get('input_line_ids')],
                'date_from': from_date,
                'date_to': to_date,
                'month': run_data.get('month'),
                'pb_type': run_data.get('pb_type'),
                'tax_hr_lines_ids': tx_bk_id,
                'credit_note': run_data.get('credit_note'),
                'company_id': employee.company_id.id,
            }
            payslips += self.env['hr.payslip'].create(res)
        payslips.compute_sheet()
        return {'type': 'ir.actions.act_window_close'}


class HrLeaveTypeInherit(models.Model):
    _inherit = 'hr.leave.type'

    reimbursement = fields.Boolean(default=False)
