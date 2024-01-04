from odoo import fields, models, api, _
from odoo import exceptions
from dateutil.relativedelta import relativedelta


class SalIncreaseLine(models.Model):
    _name = 'sal.increase.line'
    _description = 'Salary Increment'

    @api.depends('prev_sal', 'add_sal')
    def _compute_final_salary(self):
        for rec in self:
            rec.final_salary = rec.prev_sal + \
                rec.add_sal if rec.prev_sal and rec.add_sal else 0.0

    prev_sal = fields.Float('Previous Salary', required=True, readonly=True)
    add_sal = fields.Float('Additional Salary', required=True, readonly=True)
    final_salary = fields.Float(
        'Final Salary', compute='_compute_all', store=True)
    effective_date = fields.Date(
        'Effective Date', required=True, readonly=True)
    contract_id = fields.Many2one(
        'hr.contract', string='Contract Id', required=True)

    def _calculate_grade(self):
        today = fields.Date.today()
        difference_in_years = relativedelta(
            today, self.contract_id.date_start).years
        grade = (self.contract_id.basic_sal * 0.01) * difference_in_years
        return grade

    def _update_tax_hr_records(self, mn, yrs, wage, grade):
        tax_hr_records = self.contract_id.tax_book_id.tax_hr_id.filtered(
            lambda l: (l.month == str(mn) and l.year ==
                       str(yrs)) or (l.year > str(yrs))
        )
        for record in tax_hr_records:
            record.act_sal = wage + grade + wage * (18.33 / 100) + wage * (
                1.67 / 100) - self.contract_id.cit - self.contract_id.ssfr - (wage * 0.31)
            record.th_sal = wage + grade + wage * (18.33 / 100) + wage * (
                1.67 / 100) - self.contract_id.cit - self.contract_id.ssfr - (wage * 0.31)
            record.sal_before_tax = wage + grade
            if not self.contract_id.is_prob:
                record.cur_ssf = (wage * 0.31)
                record.act_pf_gra_amt = (wage * (18.33 / 100))
                record.act_ins = (wage * (1.67 / 100))
                record.cur_ssfr = (self.contract_id.ssfr)
                record.cur_cit = (self.contract_id.cit)

    def increase_salary(self):
        for rec in self:
            if rec.add_sal > 0.0 and rec.effective_date:
                rec.contract_id.wage += rec.add_sal
                mnth = rec.effective_date.month
                yrs = rec.effective_date.year
                grade = rec._calculate_grade()
                rec._update_tax_hr_records(
                    mnth, yrs, rec.contract_id.wage, grade)
                rec.contract_id.tax_book_id.update_amount()
            else:
                raise exceptions.Warning(
                    _('Salary Increment Amount/ Date is not set'))
