from odoo import fields, models, api, _
from odoo.exceptions import UserError
from dateutil.relativedelta import relativedelta
from datetime import datetime
import calendar
# import logging
# _logger = logging.getLogger(__name__)


class PayrollTaxInfo(models.Model):
    _name = 'hr.tax.info'
    _inherit = 'mail.thread'

    def compute_amount(self):
        if self.state != 'done':
            self.total_earn = sum(line.th_sal for line in self.tax_hr_id)
            self.total_earn_real = (
                sum(line.sal_before_tax for line in self.tax_hr_id) +
                sum(line.act_pf_gra_amt for line in self.tax_hr_id) +
                sum(line.act_ins for line in self.tax_hr_id)
            )
            self.total_lip = min(40000, self.contract_id.total_lip)
            self.var_inc = sum(line.var_inc for line in self.tax_hr_id)
            self.fes_allowance = self.contract_id.fes_allow
            self.total_ssf = sum(line.cur_ssf for line in self.tax_hr_id) + \
                sum(line.cur_ssfr for line in self.tax_hr_id)
            self.total_cit = sum(line.cur_cit for line in self.tax_hr_id)
            total_ssf_and_cit = self.total_ssf + self.total_cit
            tax_percentage = 33 / 100
            minimum_ssf_cit_deduction = min(
                self.total_earn_real * tax_percentage, 500000)
            self.total_ssf_cit_ded = min(
                total_ssf_and_cit, minimum_ssf_cit_deduction)
            self.total_ded = self.total_lip + self.total_ssf_cit_ded
            self.net_tax_sal = self.total_earn_real - self.total_ded
            self.net_with_var = self.net_tax_sal + self.var_inc

    def compute_net_tax(self):
        if self.state != 'done':
            net_tax_pay = sum(
                line.net_liab for line in self.tax_adjust_id if line.sal_type == 'reg')
            tot_sst = sum(
                line.on_pr for line in self.tax_adjust_id if line.sal_type == 'reg')
            tot_tds = sum(
                line.total_tds for line in self.tax_adjust_id if line.sal_type == 'reg')
            tm_sst = sum(
                line.sst_this_month for line in self.tax_adjust_id if line.sal_type == 'reg')
            tm_tds = sum(
                line.tds_this_month for line in self.tax_adjust_id if line.sal_type == 'reg')

            self.net_tax_pay = net_tax_pay
            self.tot_sst = tot_sst
            self.tot_tds = tot_tds
            self.tm_tds = tm_tds
            self.tm_sst = tm_sst

    def unlink(self):
        if any(self.filtered(lambda payslip: payslip.state not in ('draft'))):
            raise UserError(
                _('You cannot delete a taxbook which is not draft !'))
        return super(PayrollTaxInfo, self).unlink()

    name = fields.Char('Name', required=True)
    active = fields.Boolean(default=True)
    contract_id = fields.Many2one('hr.contract', string='Contract')
    contract_ref_id = fields.Many2one('hr.contract', string='Contract Ref.')
    employee_id = fields.Many2one(
        'hr.employee', string='Employee', required=True)
    currency_id = fields.Many2one('res.currency', string='Currency')
    total_ssf = fields.Monetary(
        'Total SSF Fund',   readonly=True, track_visibility='always')
    total_cit = fields.Monetary(
        'Total CIT Fund',   readonly=True, track_visibility='always')
    total_earn = fields.Monetary(
        'Total Earning(Estimated)',   readonly=True,  track_visibility='always')
    total_earn_real = fields.Monetary(
        'Total Earning(Real)',  readonly=True,  track_visibility='always')
    total_lip = fields.Monetary(
        'Insurance Premium', readonly=True, track_visibility='always')
    total_ded = fields.Monetary(
        'Total Ded',  readonly=True, track_visibility='always')
    total_ssf_cit_ded = fields.Monetary(
        'Total SSF and CIT Ded',  readonly=True, track_visibility='always')
    net_tax_sal = fields.Monetary(
        'Net Taxable Salary(w/o var)', readonly=True, track_visibility='always')
    net_with_var = fields.Monetary(
        'Net Taxable Salary', readonly=True, track_visibility='always')
    fes_allowance = fields.Monetary(
        'Dashain Allowance', readonly=True, track_visibility='always')
    tax_hr_id = fields.One2many(
        'hr.tax.line', 'tax_info_id', string='Tax Lines')
    cur_year = fields.Char('Year')
    cur_month = fields.Selection(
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
    cur_var_amt = fields.Monetary(
        'Current Month Var Income', readonly=True,  track_visibility='always')
    var_inc = fields.Monetary('Total Varriable Income',
                              readonly=True,  track_visibility='always')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('running', 'Running'),
        ('done', 'Closed'),], string='Status', index=True, readonly=True, copy=False, default='draft')

    tax_adjust_id = fields.One2many(
        'hr.tax.adjust', 'tax_line_id', string='Tax Lines')
    tds_adjust_id = fields.One2many(
        'hr.tds.adjust', 'tax_line_id', string='Tds Adjust Lines')
    total_tax_paid = fields.Monetary(
        'Total Tax Paid', store=True, readonly=True, compute='_compute_price_amnt', track_visibility='always')
    tot_net_liab = fields.Monetary(
        'Net Liability', readonly=True)
    rem_pay = fields.Monetary('Remaining Pay', readonly=True)
    rem_next_month = fields.Monetary(
        'To Pay Next Month', readonly=True)
    month_rem = fields.Integer(
        'Remaining Month', readonly=True)
    tax_history_id = fields.One2many(
        'hr.tax.history', 'tax_history_id', string='Tax Lines')

    net_tax_pay = fields.Monetary(
        'Net Tax', readonly=True, track_visibility='always')
    tot_tds = fields.Monetary('Net TDS', readonly=True,
                              track_visibility='always')
    tot_sst = fields.Monetary('Net SST', readonly=True,
                              track_visibility='always')
    tm_tds = fields.Monetary(
        'TDS this month', readonly=True, track_visibility='always')
    tm_sst = fields.Monetary(
        'SST this month', readonly=True, track_visibility='always')

    etds_grp = fields.Selection([
        ('20', '20'),
        ('33', '33')], string='ETDS Group', compute='_compute_etds_grp', store=True)

    @api.depends('net_tax_sal', 'employee_id.marital')
    def _compute_etds_grp(self):
        for rec in self:
            if rec.state != 'done':
                if (rec.net_tax_sal > 500000 and rec.employee_id.marital == 'single') or (rec.net_tax_sal > 600000 and rec.employee_id.marital == 'married'):
                    rec.etds_grp = '20'
                else:
                    rec.etds_grp = '33'
            else:
                if not rec.etds_grp:
                    if (rec.net_tax_sal > 400000 and rec.employee_id.marital == 'single') or (rec.net_tax_sal > 450000 and rec.employee_id.marital == 'married'):
                        rec.etds_grp = '20'
                    else:
                        rec.etds_grp = '33'

    def update_etds_grp(self):
        for rec in self:
            rec._compute_etds_grp()

    def update_amount(self):
        if self.state != 'done':
            self.total_earn = sum(line.th_sal for line in self.tax_hr_id)
            self.total_earn_real = (
                sum(line.sal_before_tax for line in self.tax_hr_id) +
                sum(line.act_pf_gra_amt for line in self.tax_hr_id) +
                sum(line.act_ins for line in self.tax_hr_id)
            )
            self.total_lip = min(40000, self.contract_id.total_lip)
            self.var_inc = sum(line.var_inc for line in self.tax_hr_id)
            self.fes_allowance = self.contract_id.fes_allow
            self.total_ssf = sum(line.cur_ssf for line in self.tax_hr_id) + \
                sum(line.cur_ssfr for line in self.tax_hr_id)
            self.total_cit = sum(line.cur_cit for line in self.tax_hr_id)
            total_ssf_and_cit = self.total_ssf + self.total_cit
            tax_percentage = 33 / 100
            minimum_ssf_cit_deduction = min(
                self.total_earn_real * tax_percentage, 500000)
            self.total_ssf_cit_ded = min(
                total_ssf_and_cit, minimum_ssf_cit_deduction)
            self.total_ded = self.total_lip + self.total_ssf_cit_ded
            self.net_tax_sal = self.total_earn_real - self.total_ded
            self.net_with_var = self.net_tax_sal + self.var_inc

    def compute_tax_sheets(self):
        if self.contract_id and self.state != 'done':
            cur_id = self.id
            year = datetime.now().year
            m_obj = datetime.now().month
            taxhr_id = self.env['hr.tax.info'].search([('id', '=', cur_id)])
            if taxhr_id:
                for lines in taxhr_id.tax_hr_id:
                    lines.unlink()
            lst = []
            all_months = ['1', '2', '3', '4', '5',
                          '6', '7', '8', '9', '10', '11', '12']
            left_months = list(set(all_months))
            left_months.sort(key=int)
            fmt = '%Y-%m-%d'

            if self.contract_id.is_prob:
                for month in left_months:
                    grade = 0.0
                    if m_obj > 6:
                        if int(month) > 6 and int(month) < m_obj:
                            data = {
                                'year': str(year),
                                'month': month,
                                'th_sal': 0.0,
                                'act_sal': 0.0,
                                'sal_before_tax': 0.0,
                                'act_pf_gra_amt': 0.0,
                                'act_ins': 0.0,
                                'cur_ssf': 0.0,
                                'cur_cit': 0.0,
                                'cur_ssfr': 0.0,
                                'grade': 0.0,
                                'tax_info_id': cur_id
                            }
                            lst.append(data)

                        elif int(month) > 6 and int(month) >= m_obj:
                            data = {
                                'year': str(year),
                                'month': month,
                                'th_sal': self.contract_id.wage,
                                'act_sal': self.contract_id.wage,
                                'sal_before_tax': self.contract_id.wage,
                                'act_pf_gra_amt': 0.0,
                                'act_ins': 0.0,
                                'cur_ssf': 0.0,
                                'cur_cit': 0.0,
                                'cur_ssfr': 0.0,
                                'grade': 0.0,
                                'tax_info_id': cur_id
                            }
                            lst.append(data)

                        else:
                            data = {
                                'year': str(year + 1),
                                'month': month,
                                'th_sal': self.contract_id.wage,
                                'act_sal': self.contract_id.wage,
                                'sal_before_tax': self.contract_id.wage,
                                'act_pf_gra_amt': 0.0,
                                'act_ins': 0.0,
                                'cur_ssf': 0.0,
                                'cur_cit': 0.0,
                                'cur_ssfr': 0.0,
                                'grade': 0.0,
                                'tax_info_id': cur_id
                            }
                            lst.append(data)

                    if m_obj < 7:
                        if int(month) < 7 and int(month) < m_obj:
                            data = {
                                'year': str(year),
                                'month': month,
                                'th_sal': 0.0,
                                'act_sal': 0.0,
                                'sal_before_tax': 0.0,
                                'act_pf_gra_amt': 0.0,
                                'act_ins': 0.0,
                                'cur_ssf': 0.0,
                                'cur_cit': 0.0,
                                'cur_ssfr': 0.0,
                                'grade': 0.0,
                                'tax_info_id': cur_id
                            }
                            lst.append(data)

                        elif int(month) < 7 and int(month) >= m_obj:
                            data = {
                                'year': str(year),
                                'month': month,
                                'th_sal': self.contract_id.wage,
                                'act_sal': self.contract_id.wage,
                                'sal_before_tax': self.contract_id.wage,
                                'act_pf_gra_amt': 0.0,
                                'act_ins': 0.0,
                                'cur_ssf': 0.0,
                                'cur_cit': 0.0,
                                'cur_ssfr': 0.0,
                                'grade': 0.0,
                                'tax_info_id': cur_id
                            }
                            lst.append(data)

                        else:
                            data = {
                                'year': str(year - 1),
                                'month': month,
                                'th_sal': 0.0,
                                'act_sal': 0.0,
                                'sal_before_tax': 0.0,
                                'act_pf_gra_amt': 0.0,
                                'act_ins': 0.0,
                                'cur_ssf': 0.0,
                                'cur_cit': 0.0,
                                'cur_ssfr': 0.0,
                                'grade': 0.0,
                                'tax_info_id': cur_id
                            }
                            lst.append(data)

            else:
                for month in left_months:
                    grade = 0.0
                    if m_obj > 6:
                        if int(month) > 6 and int(month) < m_obj:
                            date = str(year) + '-' + str(month) + \
                                '-' + str(calendar.mdays[int(month)])
                            d1 = datetime.strptime(date, fmt).date()
                            difference_in_years = relativedelta(
                                d1, self.contract_id.date_start).years
                            if difference_in_years > 0:
                                grade = (self.contract_id.basic_sal *
                                         0.01) * difference_in_years
                            data = {
                                'year': str(year),
                                'month': month,
                                'th_sal': 0.0,
                                'act_sal': 0.0,
                                'sal_before_tax': 0.0,
                                'act_pf_gra_amt': 0.0,
                                'act_ins': 0.0,
                                'cur_ssf': 0.0,
                                'cur_cit': 0.0,
                                'cur_ssfr': 0.0,
                                'grade': 0.0,
                                'tax_info_id': cur_id
                            }
                            lst.append(data)

                        elif int(month) > 6 and int(month) >= m_obj:
                            date = str(year) + '-' + str(month) + \
                                '-' + str(calendar.mdays[int(month)])
                            d1 = datetime.strptime(date, fmt).date()
                            difference_in_years = relativedelta(
                                d1, self.contract_id.date_start).years
                            if difference_in_years > 0:
                                grade = (self.contract_id.basic_sal *
                                         0.01) * difference_in_years
                            data = {
                                'year': str(year),
                                'month': month,
                                'th_sal': self.contract_id.wage + grade + self.contract_id.basic_sal * (18.33/100) + self.contract_id.basic_sal * (1.67/100) - self.contract_id.cit - self.contract_id.ssfr - self.contract_id.basic_sal * 0.31,
                                'act_sal': self.contract_id.wage + grade + self.contract_id.basic_sal * (18.33/100) + self.contract_id.basic_sal * (1.67/100) - self.contract_id.cit - self.contract_id.ssfr - self.contract_id.basic_sal * 0.31,
                                'sal_before_tax': self.contract_id.wage + grade,
                                'act_pf_gra_amt': self.contract_id.basic_sal * (18.33/100),
                                'act_ins': self.contract_id.basic_sal * (1.67/100),
                                'cur_ssf': self.contract_id.basic_sal * 0.31,
                                'cur_cit': self.contract_id.cit,
                                'cur_ssfr': self.contract_id.ssfr,
                                'grade': grade,
                                'tax_info_id': cur_id
                            }
                            lst.append(data)

                        else:
                            date = str(year + 1) + '-' + str(month) + \
                                '-' + str(calendar.mdays[int(month)])
                            d1 = datetime.strptime(date, fmt).date()
                            difference_in_years = relativedelta(
                                d1, self.contract_id.date_start).years
                            if difference_in_years > 0:
                                grade = (self.contract_id.basic_sal *
                                         0.01) * difference_in_years
                            data = {
                                'year': str(year + 1),
                                'month': month,
                                'th_sal': self.contract_id.wage + grade + self.contract_id.basic_sal * (18.33/100) + self.contract_id.basic_sal * (1.67/100) - self.contract_id.cit - self.contract_id.ssfr - self.contract_id.basic_sal * 0.31,
                                'act_sal': self.contract_id.wage + grade + self.contract_id.basic_sal * (18.33/100) + self.contract_id.basic_sal * (1.67/100) - self.contract_id.cit - self.contract_id.ssfr - self.contract_id.basic_sal * 0.31,
                                'sal_before_tax': self.contract_id.wage + grade,
                                'act_pf_gra_amt': self.contract_id.basic_sal * (18.33/100),
                                'act_ins': self.contract_id.basic_sal * (1.67/100),
                                'cur_ssf': self.contract_id.basic_sal * 0.31,
                                'cur_cit': self.contract_id.cit,
                                'cur_ssfr': self.contract_id.ssfr,
                                'grade': grade,
                                'tax_info_id': cur_id
                            }
                            lst.append(data)

                    if m_obj < 7:
                        if int(month) < 7 and int(month) < m_obj:
                            date = str(year) + '-' + str(month) + \
                                '-' + str(calendar.mdays[int(month)])
                            d1 = datetime.strptime(date, fmt).date()
                            difference_in_years = relativedelta(
                                d1, self.contract_id.date_start).years
                            if difference_in_years > 0:
                                grade = (self.contract_id.basic_sal *
                                         0.01) * difference_in_years
                            data = {
                                'year': str(year),
                                'month': month,
                                'th_sal': 0.0,
                                'act_sal': 0.0,
                                'sal_before_tax': 0.0,
                                'act_pf_gra_amt': 0.0,
                                'act_ins': 0.0,
                                'cur_ssf': 0.0,
                                'cur_cit': 0.0,
                                'cur_ssfr': 0.0,
                                'grade': 0.0,
                                'tax_info_id': cur_id
                            }
                            lst.append(data)

                        elif int(month) < 7 and int(month) >= m_obj:
                            date = str(year) + '-' + str(month) + \
                                '-' + str(calendar.mdays[int(month)])
                            d1 = datetime.strptime(date, fmt).date()
                            difference_in_years = relativedelta(
                                d1, self.contract_id.date_start).years
                            if difference_in_years > 0:
                                grade = (self.contract_id.basic_sal *
                                         0.01) * difference_in_years
                            data = {
                                'year': str(year),
                                'month': month,
                                'th_sal': self.contract_id.wage + grade + self.contract_id.basic_sal * (18.33/100) + self.contract_id.basic_sal * (1.67/100) - self.contract_id.cit - self.contract_id.ssfr - self.contract_id.basic_sal * 0.31,
                                'act_sal': self.contract_id.wage + grade + self.contract_id.basic_sal * (18.33/100) + self.contract_id.basic_sal * (1.67/100) - self.contract_id.cit - self.contract_id.ssfr - self.contract_id.basic_sal * 0.31,
                                'sal_before_tax': self.contract_id.wage + grade,
                                'act_pf_gra_amt': self.contract_id.basic_sal * (18.33/100),
                                'act_ins': self.contract_id.basic_sal * (1.67/100),
                                'cur_ssf': self.contract_id.basic_sal * 0.31,
                                'cur_cit': self.contract_id.cit,
                                'cur_ssfr': self.contract_id.ssfr,
                                'grade': grade,
                                'tax_info_id': cur_id
                            }
                            lst.append(data)

                        else:
                            date = str(year - 1) + '-' + str(month) + \
                                '-' + str(calendar.mdays[int(month)])
                            d1 = datetime.strptime(date, fmt).date()
                            difference_in_years = relativedelta(
                                d1, self.contract_id.date_start).years
                            if difference_in_years > 0:
                                grade = (self.contract_id.basic_sal *
                                         0.01) * difference_in_years
                            data = {
                                'year': str(year - 1),
                                'month': month,
                                'th_sal': 0.0,
                                'act_sal': 0.0,
                                'sal_before_tax': 0.0,
                                'act_pf_gra_amt': 0.0,
                                'act_ins': 0.0,
                                'cur_ssf': 0.0,
                                'cur_cit': 0.0,
                                'cur_ssfr': 0.0,
                                'grade': 0.0,
                                'tax_info_id': cur_id
                            }
                            lst.append(data)

            HrTaxLines = self.env['hr.tax.line']

            for data in lst:
                HrTaxLines.create(data)

            self.update_amount()
            self.state = 'running'

    def calc_tax(self):
        if self.state != 'done':
            cur_id = self.id
            taxhr_id = self.env['hr.tax.info'].search(
                [('id', '=', cur_id)], limit=1)

            total_tax_paid = sum(
                line.net_liab_this_month for line in self.tax_history_id if line.month != self.cur_month)
            history_count = sum(
                line.month != self.cur_month for line in self.tax_history_id)
            r_month = taxhr_id.tax_hr_id.search_count(
                [('tax_info_id', '=', taxhr_id.id), ('act_sal', '=', 0.0), ('sal_before_tax', '=', 0.0)])
            dash = taxhr_id.tax_hr_id.search([('month', '=', 13)])
            total_month = len(taxhr_id.tax_hr_id) - \
                1 if dash else len(taxhr_id.tax_hr_id)
            month_rem = total_month - history_count - r_month
            if month_rem < 1:
                month_rem = 1

            if taxhr_id:
                for lines in taxhr_id.tax_adjust_id:
                    lines.unlink()

            if taxhr_id.employee_id.id != taxhr_id.contract_id.employee_id.id:
                raise UserError(
                    _('Contracts Employee ID and TaxBook Employee Id Must Be same'))

            on_pr = tn_pr = tw_pr = thx_pr = th_pr = thn_pr = 0.0

            if taxhr_id.contract_id.is_prob or (not taxhr_id.contract_id.is_prob and taxhr_id.contract_id.act_end_prob_date.year == int(taxhr_id.cur_year) and taxhr_id.contract_id.act_end_prob_date.month > int(taxhr_id.cur_month)):
                on_pr = (taxhr_id.tax_hr_id.filtered(
                    lambda l: l.month == taxhr_id.cur_month).act_sal * 0.01)
                total_tax_liab = on_pr+tn_pr+tw_pr+th_pr+thx_pr+thn_pr
                total_tds = tn_pr+tw_pr+th_pr+thx_pr+thn_pr
                net_liab = total_tax_liab + total_tax_paid
                sst_this_month = (on_pr)
                tds_this_month = (total_tds)
                liab_this_month = (total_tax_liab)

            else:
                if taxhr_id.employee_id.marital == 'single':

                    if taxhr_id.net_tax_sal > 500000 and taxhr_id.net_tax_sal <= 700000:
                        tn_pr = ((taxhr_id.net_tax_sal-500000)*0.1)

                    elif taxhr_id.net_tax_sal > 700000 and taxhr_id.net_tax_sal <= 1000000:
                        tn_pr = ((200000)*0.1)
                        tw_pr = ((taxhr_id.net_tax_sal-700000)*0.2)

                    elif taxhr_id.net_tax_sal > 1000000 and taxhr_id.net_tax_sal <= 2000000:
                        tn_pr = ((200000)*0.1)
                        tw_pr = ((300000)*0.2)
                        th_pr = ((taxhr_id.net_tax_sal-1000000)*0.3)

                    elif taxhr_id.net_tax_sal > 2000000 and taxhr_id.net_tax_sal <= 5000000:
                        tn_pr = ((200000)*0.1)
                        tw_pr = ((300000)*0.2)
                        th_pr = ((1000000)*0.3)
                        thx_pr = ((taxhr_id.net_tax_sal-2000000)*0.36)

                    elif taxhr_id.net_tax_sal > 5000000:
                        tn_pr = ((200000)*0.1)
                        tw_pr = ((300000)*0.2)
                        th_pr = ((1000000)*0.3)
                        thx_pr = ((3000000)*0.36)
                        thn_pr = ((taxhr_id.net_tax_sal-5000000)*0.39)

                elif taxhr_id.employee_id.marital == 'married':

                    if taxhr_id.net_tax_sal > 600000 and taxhr_id.net_tax_sal <= 800000:
                        tn_pr = ((taxhr_id.net_tax_sal-600000)*0.1)

                    elif taxhr_id.net_tax_sal > 800000 and taxhr_id.net_tax_sal <= 1100000:
                        tn_pr = ((200000)*0.1)
                        tw_pr = ((taxhr_id.net_tax_sal-800000)*0.2)

                    elif taxhr_id.net_tax_sal > 1100000 and taxhr_id.net_tax_sal <= 2000000:
                        tn_pr = ((200000)*0.1)
                        tw_pr = ((300000)*0.2)
                        th_pr = ((taxhr_id.net_tax_sal-1100000)*0.3)

                    elif taxhr_id.net_tax_sal > 2000000 and taxhr_id.net_tax_sal <= 5000000:
                        tn_pr = ((200000)*0.1)
                        tw_pr = ((300000)*0.2)
                        th_pr = ((900000)*0.3)
                        thx_pr = ((taxhr_id.net_tax_sal-2000000)*0.36)

                    elif taxhr_id.net_tax_sal > 5000000:
                        tn_pr = ((200000)*0.1)
                        tw_pr = ((300000)*0.2)
                        th_pr = ((900000)*0.3)
                        thx_pr = ((3000000)*0.36)
                        thn_pr = ((taxhr_id.net_tax_sal-5000000)*0.39)

                total_tds = tn_pr+tw_pr+th_pr+thx_pr+thn_pr
                total_tax_liab = on_pr+tn_pr+tw_pr+th_pr+thx_pr+thn_pr
                if (taxhr_id.employee_id.marital == 'single' and taxhr_id.net_tax_sal <= 500000) or \
                    (taxhr_id.employee_id.marital == 'married' and taxhr_id.net_tax_sal <= 600000):
                    net_liab = total_tax_paid
                else:
                    net_liab = total_tax_liab
                sst_this_month = (on_pr/month_rem)
                tds_this_month = ((net_liab - total_tax_paid) /
                                  month_rem) if (net_liab - total_tax_paid) > 0.0 else 0.0
                liab_this_month = ((net_liab - total_tax_paid) /
                                   month_rem) if (net_liab - total_tax_paid) > 0.0 else 0.0

            HrTaxAdjust = self.env['hr.tax.adjust']
            HrTaxAdjust.create({
                'year': taxhr_id.cur_year,
                'month': taxhr_id.cur_month,
                'on_pr': on_pr,
                'tn_pr': tn_pr,
                'tw_pr': tw_pr,
                'th_pr': th_pr,
                'thx_pr': thx_pr,
                'thn_pr': thn_pr,
                'total_tds': total_tds,
                'total_tax_liab': total_tax_liab,
                'sal_type': 'reg',
                'net_liab': net_liab,
                'sst_this_month': sst_this_month,
                'tds_this_month': tds_this_month,
                'liab_this_month': liab_this_month,
                'tax_line_id': cur_id
            })
            taxhr_id.compute_net_tax()

    def calc_tax_paid(self):
        if self.state != 'done':
            cur_id = self.id
            taxhr_id = self.env['hr.tax.info'].search(
                [('id', '=', cur_id)], limit=1)

            for line in taxhr_id.tax_adjust_id:
                tds_adj_id = taxhr_id.tds_adjust_id.search(
                    [('month', '=', line.month), ('year', '=', line.year), ('tax_line_id', '=', taxhr_id.id)], limit=1)
                tds_adj = tds_adj_id.tds_adj
                HrTaxPaid = self.env['hr.tax.history']
                Hr_Exist = self.env['hr.tax.history'].search([('year', '=', taxhr_id.cur_year), ('month', '=', taxhr_id.cur_month), (
                    'tax_history_id.employee_id', '=', taxhr_id.employee_id.id), ('tax_history_id', '=', cur_id)], limit=1)
                if not Hr_Exist and line.month == taxhr_id.cur_month and not line.month == '13':
                    HrTaxPaid.create({
                        'year': line.year,
                        'month': line.month,
                        'on_pr': line.on_pr,
                        'tn_pr': line.tn_pr,
                        'tw_pr': line.tw_pr,
                        'th_pr': line.th_pr,
                        'thx_pr': line.thx_pr,
                        'thn_pr': line.thn_pr,
                        'total_tds': line.total_tds,
                        'total_tax_liab': line.total_tax_liab,
                        'net_liab': line.net_liab,
                        'tds_adj': tds_adj,
                        'liab_this_month': line.liab_this_month,
                        'net_liab_this_month': line.liab_this_month + tds_adj,
                        'tax_history_id': cur_id
                    })
                elif Hr_Exist:
                    Hr_Exist.update({
                        'on_pr': line.on_pr,
                        'tn_pr': line.tn_pr,
                        'tw_pr': line.tw_pr,
                        'th_pr': line.th_pr,
                        'thx_pr': line.thx_pr,
                        'thn_pr': line.thn_pr,
                        'total_tds': line.total_tds,
                        'total_tax_liab': line.total_tax_liab,
                        'net_liab': line.net_liab,
                        'tds_adj': tds_adj,
                        'liab_this_month': line.liab_this_month,
                        'net_liab_this_month': line.liab_this_month + tds_adj,
                    })

            history_count = len(taxhr_id.tax_history_id)
            r_month = taxhr_id.tax_hr_id.search_count(
                [('tax_info_id', '=', taxhr_id.id), ('act_sal', '=', 0.0), ('sal_before_tax', '=', 0.0)])
            dash = taxhr_id.tax_hr_id.search(
                [('tax_info_id', '=', taxhr_id.id), ('month', '=', 13)])
            total_month = len(taxhr_id.tax_hr_id) - \
                1 if dash else len(taxhr_id.tax_hr_id)
            taxhr_id.month_rem = total_month - history_count - r_month

            taxhr_id.total_tax_paid = sum(
                line.net_liab_this_month for line in taxhr_id.tax_history_id)
            taxhr_id.tot_net_liab = 0.0 if not taxhr_id.tax_history_id else [
                line.net_liab for line in taxhr_id.tax_history_id][-1]
            taxhr_id.rem_pay = taxhr_id.tot_net_liab - taxhr_id.total_tax_paid
            if taxhr_id.month_rem != 0:
                taxhr_id.rem_next_month = taxhr_id.rem_pay/taxhr_id.month_rem
            else:
                taxhr_id.rem_next_month = 0


class PayrollTaxLine(models.Model):
    _name = 'hr.tax.line'

    @api.depends('month')
    def _onchange_month(self):
        for rec in self:
            rec.month_name = dict(
                rec._fields['month'].selection).get(rec.month)

    year = fields.Char('Year')
    month_name = fields.Char('Month', compute='_onchange_month', store=True)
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
    th_sal = fields.Monetary('Estimated Taxable Salary',
                             digits=(16, 2), required=True)
    currency_id = fields.Many2one('res.currency', string='Currency')
    state = fields.Selection(
        [('draft', 'Draft'), ('confirmed', 'Paid')], 'State', default='draft')
    act_sal = fields.Monetary('Taxable Salary', required=True)
    cur_ssf = fields.Monetary('SSF Amount', required=True)
    grade = fields.Monetary('Grade', required=True)
    sal_before_tax = fields.Monetary(
        'Salary Before Tax', required=True)
    act_pf_gra_amt = fields.Monetary(
        'PF and Gratuity Amount', required=True)
    act_ins = fields.Monetary('Insurance', required=True)
    tax_info_id = fields.Many2one('hr.tax.info', string='Tax Info Id')
    var_inc = fields.Monetary('Varriable Income this month')
    cur_cit = fields.Monetary('CIT Amount')
    cur_ssfr = fields.Monetary('SSFR Amount')
