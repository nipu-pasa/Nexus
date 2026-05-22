from odoo import fields, models, api, _
from odoo.exceptions import UserError
import nepali_datetime


class TaxLine(models.Model):
    _name = 'hr.tax.line'
    _description = 'Payroll Tax Line'

    def _get_years(self):
        current_year = nepali_datetime.date.from_datetime_date(
            fields.Date.today()).year
        years = [(str(year), str(year))
                 for year in range(current_year - 5, current_year + 5)]
        return years

    year_selection = fields.Selection(selection='_get_years', string="Year")
    month_selection = fields.Selection(
        [
            ('1', 'Baishakh'), ('2', 'Jestha'), ('3', 'Asar'), ('4', 'Shrawan'),
            ('5', 'Bhadra'), ('6', 'Aswin'), ('7', 'Kartik'), ('8', 'Mangsir'),
            ('9', 'Poush'), ('10', 'Magh'), ('11', 'Falgun'), ('12', 'Chaitra')
        ], string="Month")
    estimated_salary = fields.Monetary(string='Estimated Gross Salary')
    gross_salary = fields.Monetary(string='Gross Salary')
    pf_amount = fields.Monetary('Provident Fund (10%)')
    gratuity_amount = fields.Monetary('Gratuity (8.33%)')
    ins_amount = fields.Monetary('Insurance (1.67%)')
    cit_amount = fields.Monetary('CIT Amount')
    ssf_amount = fields.Monetary('SSF (31%)')
    state = fields.Selection([('draft', 'Draft'), ('confirmed', 'Confirmed')], string='State', default='draft')
    currency_id = fields.Many2one('res.currency', string='Currency')
    tax_info_id = fields.Many2one('hr.tax.info', string='Tax Information', ondelete='cascade')
    is_dashain_batch = fields.Boolean(default=False, string="Is Dashain")
    sequence = fields.Integer(string="Fiscal Month Sequence", compute='_compute_sequence', store=True)

    @api.depends('month_selection')
    def _compute_sequence(self):
        """Compute fiscal sequence number based on Nepali fiscal year (Shrawan to Asar)."""
        fiscal_month_order = {
            '4': 1,
            '5': 2,
            '6': 3,
            '7': 4,
            '8': 5,
            '9': 6,
            '10': 7,
            '11': 8,
            '12': 9,
            '1': 10,
            '2': 11,
            '3': 12
        }
        for rec in self:
            rec.sequence = fiscal_month_order.get(rec.month_selection, 0)

    @api.constrains('year_selection', 'month_selection')
    def _check_year_month_selection(self):
        """Ensure tax lines with same month and year doesn't exist twice in same tax information."""
        for tax_line in self:
            count = self.env['hr.tax.line'].search_count(
                [('year_selection', '=', tax_line.year_selection), ('month_selection', '=', tax_line.month_selection), ('tax_info_id', '=', tax_line.tax_info_id.id), ('is_dashain_batch', '=', False)])
            if count > 1:
                raise UserError(
                    _('Only one tax lines with same month and year can exist in same tax information.'))


class TaxAdjustment(models.Model):
    _name = 'hr.tax.adjust'
    _description = 'Payroll Tax Adjustments'

    def _get_years(self):
        current_year = nepali_datetime.date.from_datetime_date(
            fields.Date.today()).year
        years = [(str(year), str(year))
                 for year in range(current_year - 5, current_year + 5)]
        return years

    year_selection = fields.Selection(selection='_get_years', string="Year")
    month_selection = fields.Selection(
        [
            ('1', 'Baishakh'), ('2', 'Jestha'), ('3', 'Asar'), ('4', 'Shrawan'),
            ('5', 'Bhadra'), ('6', 'Aswin'), ('7', 'Kartik'), ('8', 'Mangsir'),
            ('9', 'Poush'), ('10', 'Magh'), ('11', 'Falgun'), ('12', 'Chaitra')
        ], string="Month")
    one_percent_sst = fields.Monetary(string='1% SST')
    ten_percent_tds = fields.Monetary(string='10% TDS')
    twenty_percent_tds = fields.Monetary(string='20% TDS')
    thirty_percent_tds = fields.Monetary(string='30% TDS')
    thirty_six_percent_tds = fields.Monetary(string='36% TDS')
    thirty_nine_percent_tds = fields.Monetary(string='39% TDS')
    total_tds = fields.Monetary(string='Total TDS')
    total_tax_liability = fields.Monetary(string='Total Tax Liability')
    female_rebate = fields.Monetary(string='Female Rebate (10%)')
    net_liability = fields.Monetary(string='Net Liability')
    sst_this_month = fields.Monetary(string='SST This Month')
    tds_this_month = fields.Monetary(string='TDS This Month')
    liability_this_month = fields.Monetary(string='Liability This Month')
    currency_id = fields.Many2one('res.currency', string='Currency')
    tax_info_id = fields.Many2one('hr.tax.info', string='Tax Information', ondelete='cascade')


class TaxHistory(models.Model):
    _name = 'hr.tax.history'
    _description = 'Tax History'

    def _get_years(self):
        current_year = nepali_datetime.date.from_datetime_date(
            fields.Date.today()).year
        years = [(str(year), str(year))
                 for year in range(current_year - 5, current_year + 5)]
        return years

    year_selection = fields.Selection(selection='_get_years', string="Year")
    month_selection = fields.Selection(
        [
            ('1', 'Baishakh'), ('2', 'Jestha'), ('3', 'Asar'), ('4', 'Shrawan'),
            ('5', 'Bhadra'), ('6', 'Aswin'), ('7', 'Kartik'), ('8', 'Mangsir'),
            ('9', 'Poush'), ('10', 'Magh'), ('11', 'Falgun'), ('12', 'Chaitra')
        ], string="Month")
    one_percent_sst = fields.Monetary(string='1% SST')
    ten_percent_tds = fields.Monetary(string='10% TDS')
    twenty_percent_tds = fields.Monetary(string='20% TDS')
    thirty_percent_tds = fields.Monetary(string='30% TDS')
    thirty_six_percent_tds = fields.Monetary(string='36% TDS')
    thirty_nine_percent_tds = fields.Monetary(string='39% TDS')
    total_tds = fields.Monetary(string='Total TDS')
    total_tax_liability = fields.Monetary(string='Total Tax Liability')
    female_rebate = fields.Monetary(string='Female Rebate (10%)')
    net_liability = fields.Monetary(string='Net Liability')
    sst_this_month = fields.Monetary(string='SST This Month')
    tds_this_month = fields.Monetary(string='TDS This Month')
    liability_this_month = fields.Monetary(string='Liability This Month')
    currency_id = fields.Many2one('res.currency', string='Currency')
    tax_info_id = fields.Many2one('hr.tax.info', string='Tax Information', ondelete='cascade')
