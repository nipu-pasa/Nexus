from odoo import fields, models, api, _
from odoo.exceptions import UserError


class PayrollInheritTaxation(models.Model):
    _inherit = 'hr.payslip'

    tax_book_id = fields.Many2one('hr.tax.info', string='Tax Book', required=False)
    is_locked = fields.Boolean(default=False)

    def create(self, vals):
        rec = super().create(vals)
        for payslip in rec:
            payslip.default_tax_book_id()
        return rec

    def action_unlock(self):
        for payslip in self:
            payslip.is_locked = False

    def action_lock(self):
        for payslip in self:
            payslip.is_locked = True
            
    @api.onchange('employee_id')
    def _onchange_employee_id(self):
        if self.employee_id:
            self.contract_id = self.employee_id.contract_id.id

    @api.onchange('contract_id')
    def default_tax_book_id(self):
        for payslip in self:
            if payslip.contract_id:
                payslip.tax_book_id = payslip.contract_id.tax_book_id.id

    def action_compute_salary_and_tax(self):
        """ Compute salary and calculate tax if the payslip is not in 'done' state. """
        for payslip in self:
            if payslip.state != 'done':
                payslip.action_load_data()
                payslip._compute_tax()

    def action_load_data(self):
        for payslip in self:
            if payslip.state != 'done':
                payslip.worked_days_line_ids.unlink()
                existing_input_codes = payslip.input_line_ids.mapped('code')
                input_lines_to_add = payslip.get_inputs(
                    payslip.contract_id, payslip.date_from, payslip.date_to)
                new_input_lines = [
                    (0, 0, x) for x in input_lines_to_add if x['code'] not in existing_input_codes]
                worked_days_lines = payslip.get_worked_day_lines(
                    payslip.contract_id, payslip.date_from, payslip.date_to)
                payslip.write({
                    'input_line_ids': new_input_lines,
                    'worked_days_line_ids': [(0, 0, x) for x in worked_days_lines]
                })
                advance_objs = self.env['salary.payment'].search([('employee_id', '=', payslip.employee_id.id), (
                    'date', '>=', payslip.date_from), ('date', '<=', payslip.date_to), ('payment_by','=', 'next_salary')])
                if advance_objs:
                    tot_advance_amt = 0.0
                    for ad_oj in advance_objs:
                        if ad_oj.adv_sal_req_id.state in ['approved', 'paid']:
                            tot_advance_amt += ad_oj.amount
                            ad_oj.payslip_id = payslip.id
                            ad_oj.state = 'deducted'
                    payslip.input_line_ids.filtered(lambda l: l.code == 'SAR').amount = tot_advance_amt
            payslip.action_compute_sheet()

    def _compute_tax(self):
        """ Calculate tax based on Tax Book configuration. """
        for payslip in self:
            if payslip.state == 'done' or payslip.is_locked:
                return

            tx_info = payslip.tax_book_id
            if not tx_info:
                raise UserError(_("No tax book defined for this payslip."))

            tx_info.year_selection = payslip.year_selection
            tx_info.month_selection = payslip.month_selection
            tx_info.is_dashain_batch = payslip.is_dashain_batch

            gross_salary = self.line_ids.filtered(lambda l: l.code == 'TXA').amount
            pf_amount = self.line_ids.filtered(lambda l: l.code == 'PFE').amount
            gratuity_amount = self.line_ids.filtered(lambda l: l.code == 'GRA').amount
            ins_amount = self.line_ids.filtered(lambda l: l.code == 'INS').amount
            ssf_amount = self.line_ids.filtered(lambda l: l.code == 'SSF').amount
            cit_amount = self.line_ids.filtered(lambda l: l.code == 'CIT').amount

            if not payslip.is_dashain_batch:
                tx_info.tax_line_ids.filtered(lambda l: l.month_selection == payslip.month_selection and not l.is_dashain_batch).update({
                    'gross_salary': gross_salary,
                    'pf_amount': pf_amount,
                    'gratuity_amount': gratuity_amount,
                    'ins_amount': ins_amount,
                    'ssf_amount': ssf_amount,
                    'cit_amount': cit_amount,
                })
            else:
                tax_line = tx_info.tax_line_ids.filtered(lambda l: l.month_selection == payslip.month_selection and l.is_dashain_batch)
                if tax_line:
                    tax_line.update({
                    'gross_salary': gross_salary,
                    'pf_amount': 0.0,
                    'gratuity_amount': 0.0,
                    'ins_amount': 0.0,
                    'ssf_amount': 0.0,
                    'cit_amount': 0.0,
                })
                else:
                    self.env['hr.tax.line'].sudo().create({
                        'year_selection': payslip.year_selection,
                        'month_selection': payslip.month_selection,
                        'estimated_salary': gross_salary,
                        'gross_salary': gross_salary,
                        'pf_amount': 0.0,
                        'gratuity_amount': 0.0,
                        'ins_amount': 0.0,
                        'ssf_amount': 0.0,
                        'cit_amount': 0.0,
                        'tax_info_id': tx_info.id,
                        'is_dashain_batch': True
                    })
            
            tx_info.update_amount()
            tx_info.calculate_tax()
            tx_info.calculate_tax_paid()

            # Update TDS and SST
            payslip.input_line_ids.filtered(lambda l: l.code == 'TDS').amount = tx_info.tds_this_month
            payslip.input_line_ids.filtered(lambda l: l.code == 'SST').amount = tx_info.sst_this_month
            payslip.action_compute_sheet()
            
    
    def _compute_tax_dummy(self):
        """ Calculate tax based on Tax Book configuration. """
        for payslip in self:
            if payslip.state == 'done' or payslip.is_locked:
                return

            tx_info = payslip.tax_book_id
            if not tx_info:
                raise UserError(_("No tax book defined for this payslip."))

            tx_info.year_selection = payslip.year_selection
            tx_info.month_selection = payslip.month_selection
            tx_info.is_dashain_batch = payslip.is_dashain_batch

            gross_salary = self.line_ids.filtered(lambda l: l.code == 'TXA').amount
            pf_amount = self.line_ids.filtered(lambda l: l.code == 'PFE').amount
            gratuity_amount = self.line_ids.filtered(lambda l: l.code == 'GRA').amount
            ins_amount = self.line_ids.filtered(lambda l: l.code == 'INS').amount
            ssf_amount = self.line_ids.filtered(lambda l: l.code == 'SSF').amount
            cit_amount = self.line_ids.filtered(lambda l: l.code == 'CIT').amount

            if not payslip.is_dashain_batch:
                tx_info.tax_line_ids.filtered(lambda l: l.month_selection == payslip.month_selection and not l.is_dashain_batch).update({
                    'gross_salary': gross_salary,
                    'pf_amount': pf_amount,
                    'gratuity_amount': gratuity_amount,
                    'ins_amount': ins_amount,
                    'ssf_amount': ssf_amount,
                    'cit_amount': cit_amount,
                })
            else:
                tax_line = tx_info.tax_line_ids.filtered(lambda l: l.month_selection == payslip.month_selection and l.is_dashain_batch)
                if tax_line:
                    tax_line.update({
                    'gross_salary': gross_salary,
                    'pf_amount': 0.0,
                    'gratuity_amount': 0.0,
                    'ins_amount': 0.0,
                    'ssf_amount': 0.0,
                    'cit_amount': 0.0,
                })
                else:
                    self.env['hr.tax.line'].sudo().create({
                        'year_selection': payslip.year_selection,
                        'month_selection': payslip.month_selection,
                        'estimated_salary': gross_salary,
                        'gross_salary': gross_salary,
                        'pf_amount': 0.0,
                        'gratuity_amount': 0.0,
                        'ins_amount': 0.0,
                        'ssf_amount': 0.0,
                        'cit_amount': 0.0,
                        'tax_info_id': tx_info.id,
                        'is_dashain_batch': True
                    })
            
            tx_info.update_amount()
            tx_info.calculate_tax()
            tx_info.calculate_tax_paid()

            # Update TDS and SST
            # payslip.input_line_ids.filtered(lambda l: l.code == 'TDS').amount = tx_info.tds_this_month
            # payslip.input_line_ids.filtered(lambda l: l.code == 'SST').amount = tx_info.sst_this_month
            # payslip.action_compute_sheet()

    def action_payslip_done(self):
        """ Override to handle post-completion logic for payslips. """
        res = super(PayrollInheritTaxation, self).action_payslip_done()
        for payslip in self:
            tax_book = payslip.tax_book_id
            contract = payslip.contract_id

            tax_lines = tax_book.tax_line_ids.filtered(lambda l: l.month_selection == payslip.month_selection and l.is_dashain_batch == payslip.is_dashain_batch)
            tax_lines.write({'state': 'confirmed'})

            if contract and contract.under_probation and contract.probation_end_date < payslip.date_to:
                contract.under_probation = False
                tax_book.compute_tax_sheets()
            tax_book.calculate_tax_paid()
        return res
