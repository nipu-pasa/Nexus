# -*- coding:utf-8 -*-

from odoo import fields, models, _
from odoo.exceptions import UserError
import datetime

import logging
_logger = logging.getLogger(__name__)


class PayrollBatchConfirm(models.TransientModel):
    _name = "payroll.batch.confirm"

    def get_years(self):
        year_list = []
        for i in range(2020, 2030):
            year_list.append((i, str(i)))
        return year_list

    date = fields.Date('Date Account')
    journal_id = fields.Many2one('account.journal', 'Salary Journal',
                                 default=lambda self: self.env['account.journal'].search([('type', '=', 'general')],
                                                                                         limit=1))

    company_id = fields.Many2one(
        'res.company', 'Company', required=True, index=True, default=lambda self: self.env.company)

    sal_recovery_audit_dr = fields.Float(
        string='Salary for the Recovery Audit(DR)', readonly=True)
    sal_it_dept_dr = fields.Float(
        string='Salary for the IT Department(DR)', readonly=True)
    sal_and_allow_dr = fields.Float(
        string='Salary & Allowances(DR)', readonly=True)
    advance_sal_cr = fields.Float(string='Advance Sal Acc(CR)', readonly=True)
    ssf_pay_cr = fields.Float(string='SSF Fund Acc(CR)', readonly=True)
    cit_pay_cr = fields.Float(string='CIT Fund Acc(CR)', readonly=True)
    tds_pay_cr = fields.Float(string='TDS Payable Acc(CR)', readonly=True)
    sal_pay_cr = fields.Float(string='Salary Payable Acc(CR)', readonly=True)

    state = fields.Selection([('choose', 'choose'), ('get', 'get')],
                             default='choose')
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
         ], string="Month", required=True)
    year = fields.Selection(selection='get_years',
                            string='Year', default=datetime.datetime.now().year)

    def action_post_amount(self):
        line_ids = []
        currency = self.company_id.currency_id
        month_dict = {
            '1': 'Janurary',
            '2': 'Feburary',
            '3': 'March',
            '4': 'April',
            '5': 'May',
            '6': 'June',
            '7': 'July',
            '8': 'August',
            '9': 'September',
            '10': 'October',
            '11': 'November',
            '12': 'December',
            '13': 'Dashain', }
        name = _('Payslip of %s') % (month_dict[str(self.month)])

        move_dict = {
            'narration': name,
            'ref': name,
            'journal_id': self.journal_id.id,
            'date': self.date, }

        all_amounts_dr = []
        all_amounts_cr = []
        all_amounts_dr.append(
            {
                'amt': self.sal_recovery_audit_dr,
                'acc_id': self.company_id.sal_recovery_audit_acc.id
            })
        all_amounts_dr.append(
            {
                'amt': self.sal_it_dept_dr,
                'acc_id': self.company_id.sal_it_dept_acc.id
            })
        all_amounts_dr.append(
            {
                'amt': self.sal_and_allow_dr,
                'acc_id': self.company_id.sal_and_allow_acc.id
            })
        all_amounts_cr.append(
            {
                'amt': self.ssf_pay_cr,
                'acc_id': self.company_id.ssf_pay_acc.id
            })

        all_amounts_cr.append(
            {
                'amt': self.advance_sal_cr,
                'acc_id': self.company_id.advance_sal_acc.id
            })

        all_amounts_cr.append(
            {
                'amt': self.tds_pay_cr,
                'acc_id': self.company_id.tds_pay_acc.id
            })
        all_amounts_cr.append(
            {
                'amt': self.cit_pay_cr,
                'acc_id': self.company_id.cit_pay_acc.id
            })
        all_amounts_cr.append(
            {
                'amt': self.sal_pay_cr,
                'acc_id': self.company_id.sal_pay_acc.id
            })
        for k in all_amounts_dr:
            line_data = (0, 0, {
                'name': name,
                'partner_id': False,
                'account_id': k['acc_id'],
                'journal_id': self.journal_id.id,
                'date': self.date,
                'debit': k['amt'] > 0.0 and k['amt'] or 0.0,
                'credit': 0.0,
            })
            line_ids.append(line_data)
        for k in all_amounts_cr:
            line_data = (0, 0, {
                'name': name,
                'partner_id': False,
                'account_id': k['acc_id'],
                'journal_id': self.journal_id.id,
                'date': self.date,
                'credit': k['amt'] > 0.0 and k['amt'] or 0.0,
                'debit': 0.0,
            })
            line_ids.append(line_data)
        move_dict['line_ids'] = line_ids
        move = self.env['account.move'].create(move_dict)
        if not move.line_ids:
            raise UserError(_("As you installed the payroll accounting module you have to choose Debit and Credit"
                            " account for at least one salary rule in the choosen Salary Structure."))

        if move:
            move.post()
            payroll_batches = self.env['hr.payslip.run'].search(
                [('month', '=', self.month)])
            if payroll_batches:
                for batch in payroll_batches:
                    for slip in batch.slip_ids:
                        slip.tax_hr_lines_ids.calc_tax_paid()
                        slip.payment_dt = self.date
                        slip.write({'state': 'done'})
                    batch.write({'state': 'close', 'move_id': move.id})

    def action_payroll_calculate(self):
        if self.month:
            payroll_batches = self.env['hr.payslip.run'].search(
                [('month', '=', self.month)])
            if payroll_batches:
                ssfr_pay_cr = advance_sal_cr = ssf_pay_cr = tds_pay_cr = cit_pay_cr = sal_pay_cr = sst_pay_cr = tds_adjs_pay_cr = sal_adjs_pay_cr = ssf_adjs_pay_cr = 0.0
                ssfr_ra = adv_ra = ssf_ra = tds_ra = cit_ra = sal_ra = sst_ra = tds_adj_ra = sal_adj_ra = ssf_adj_ra = 0.0
                ssfr_it = adv_it = ssf_it = tds_it = cit_it = sal_it = sst_it = tds_adj_it = sal_adj_it = ssf_adj_it = 0.0
                ssfr = adv = ssf = tds = cit = sal = sst = tds_adj = sal_adj = ssf_adj = 0.0
                for batch in payroll_batches:
                    if self.year:
                        if int(batch.date_start.year) == int(self.year):
                            for slip in batch.slip_ids:
                                advance_sal_cr += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_advance').amount
                                ssf_pay_cr += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_ssf').amount
                                ssfr_pay_cr += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_ssfr').amount
                                tds_pay_cr += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_tds').amount
                                cit_pay_cr += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_cit').amount
                                sal_pay_cr += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_net_salary').amount
                                sst_pay_cr += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_sst').amount
                                tds_adjs_pay_cr += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_tds_adj').amount
                                sal_adjs_pay_cr += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.code == 'NETA').amount
                                ssf_adjs_pay_cr += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.code == 'SSFA').amount

                                if slip.employee_id.x_studio_region == 'IT':
                                    adv_it += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.sal_rule_type == 'is_advance').amount
                                    ssf_it += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.sal_rule_type == 'is_ssf').amount
                                    ssfr_it += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.sal_rule_type == 'is_ssfr').amount
                                    tds_it += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.sal_rule_type == 'is_tds').amount
                                    cit_it += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.sal_rule_type == 'is_cit').amount
                                    sal_it += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.sal_rule_type == 'is_net_salary').amount
                                    sst_it += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.sal_rule_type == 'is_sst').amount
                                    tds_adj_it += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.sal_rule_type == 'is_tds_adj').amount
                                    sal_adj_it += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.code == 'NETA').amount
                                    ssf_adj_it += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.code == 'SSFA').amount
                                elif slip.employee_id.x_studio_region == 'SG&A':
                                    adv += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.sal_rule_type == 'is_advance').amount
                                    ssf += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.sal_rule_type == 'is_ssf').amount
                                    ssfr += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.sal_rule_type == 'is_ssfr').amount
                                    tds += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.sal_rule_type == 'is_tds').amount
                                    cit += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.sal_rule_type == 'is_cit').amount
                                    sal += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.sal_rule_type == 'is_net_salary').amount
                                    sst += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.sal_rule_type == 'is_sst').amount
                                    tds_adj += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.sal_rule_type == 'is_tds_adj').amount
                                    sal_adj += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.code == 'NETA').amount
                                    ssf_adj += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.code == 'SSFA').amount

                                else:
                                    adv_ra += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.sal_rule_type == 'is_advance').amount
                                    ssf_ra += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.sal_rule_type == 'is_ssf').amount
                                    ssfr_ra += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.sal_rule_type == 'is_ssfr').amount
                                    tds_ra += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.sal_rule_type == 'is_tds').amount
                                    cit_ra += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.sal_rule_type == 'is_cit').amount
                                    sal_ra += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.sal_rule_type == 'is_net_salary').amount
                                    sst_ra += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.sal_rule_type == 'is_sst').amount
                                    tds_adj_ra += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.sal_rule_type == 'is_tds_adj').amount
                                    sal_adj_ra += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.code == 'NETA').amount
                                    ssf_adj_ra += slip.line_ids.filtered(
                                        lambda l: l.salary_rule_id.code == 'SSFA').amount
                    else:
                        for slip in batch.slip_ids:
                            advance_sal_cr += slip.line_ids.filtered(
                                lambda l: l.salary_rule_id.sal_rule_type == 'is_advance').amount
                            ssf_pay_cr += slip.line_ids.filtered(
                                lambda l: l.salary_rule_id.sal_rule_type == 'is_ssf').amount
                            ssfr_pay_cr += slip.line_ids.filtered(
                                lambda l: l.salary_rule_id.sal_rule_type == 'is_ssfr').amount
                            tds_pay_cr += slip.line_ids.filtered(
                                lambda l: l.salary_rule_id.sal_rule_type == 'is_tds').amount
                            cit_pay_cr += slip.line_ids.filtered(
                                lambda l: l.salary_rule_id.sal_rule_type == 'is_cit').amount
                            sal_pay_cr += slip.line_ids.filtered(
                                lambda l: l.salary_rule_id.sal_rule_type == 'is_net_salary').amount
                            sst_pay_cr += slip.line_ids.filtered(
                                lambda l: l.salary_rule_id.sal_rule_type == 'is_sst').amount
                            tds_adjs_pay_cr += slip.line_ids.filtered(
                                lambda l: l.salary_rule_id.sal_rule_type == 'is_tds_adj').amount
                            sal_adjs_pay_cr += slip.line_ids.filtered(
                                lambda l: l.salary_rule_id.code == 'NETA').amount
                            ssf_adjs_pay_cr += slip.line_ids.filtered(
                                lambda l: l.salary_rule_id.code == 'SSFA').amount

                            if slip.employee_id.x_studio_region == 'IT':
                                adv_it += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_advance').amount
                                ssf_it += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_ssf').amount
                                ssfr_it += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_ssfr').amount
                                tds_it += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_tds').amount
                                cit_it += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_cit').amount
                                sal_it += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_net_salary').amount
                                sst_it += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_sst').amount
                                tds_adj_it += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_tds_adj').amount
                                sal_adj_it += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.code == 'NETA').amount
                                ssf_adj_it += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.code == 'SSFA').amount
                            elif slip.employee_id.x_studio_region == 'SG&A':
                                adv += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_advance').amount
                                ssf += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_ssf').amount
                                ssfr += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_ssfr').amount
                                tds += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_tds').amount
                                cit += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_cit').amount
                                sal += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_net_salary').amount
                                sst += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_sst').amount
                                tds_adj += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_tds_adj').amount
                                sal_adj += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.code == 'NETA').amount
                                ssf_adj += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.code == 'SSFA').amount

                            else:
                                adv_ra += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_advance').amount
                                ssf_ra += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_ssf').amount
                                ssfr_ra += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_ssfr').amount
                                tds_ra += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_tds').amount
                                cit_ra += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_cit').amount
                                sal_ra += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_net_salary').amount
                                sst_ra += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_sst').amount
                                tds_adj_ra += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.sal_rule_type == 'is_tds_adj').amount
                                sal_adj_ra += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.code == 'NETA').amount
                                ssf_adj_ra += slip.line_ids.filtered(
                                    lambda l: l.salary_rule_id.code == 'SSFA').amount

                self.write({
                    'advance_sal_cr': advance_sal_cr,
                    'ssf_pay_cr': ssf_pay_cr + ssfr_pay_cr + ssf_adjs_pay_cr,
                    'tds_pay_cr': tds_pay_cr + sst_pay_cr + tds_adjs_pay_cr,
                    'cit_pay_cr': cit_pay_cr,
                    'sal_pay_cr': sal_pay_cr,
                    'sal_recovery_audit_dr': adv_ra + ssf_ra + ssfr_ra + tds_ra + sst_ra + cit_ra + sal_ra + tds_adj_ra + ssf_adj_ra,
                    'sal_it_dept_dr': adv_it + ssf_it + ssfr_it + tds_it + sst_it + cit_it + sal_it + tds_adj_it + ssf_adj_it,
                    'sal_and_allow_dr': adv + ssf + ssfr + tds + sst + cit + sal + tds_adj + ssf_adj,
                })
        self.write({'state': 'get'})
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'payroll.batch.confirm',
            'view_mode': 'form',
            'view_type': 'form',
            'res_id': self.id,
            'target': 'new',
        }


class HrPayslipRun(models.Model):
    _inherit = 'hr.payslip.run'

    move_id = fields.Many2one(
        'account.move', string='Journal Entry', readonly=False)


class HrPayslipInh(models.Model):
    _inherit = 'hr.payslip'

    payment_dt = fields.Date(string='Payment Date', readonly=False)
