from odoo import fields, models, api, _
from odoo.exceptions import UserError
from datetime import timedelta
import nepali_datetime


def extract_year_month(date):
    """Extract year and month from a date."""
    return date.year, date.month


def iterate_months(date_from, date_to):
    """Iterate through months from date_from to date_to."""
    current_date = date_from
    while current_date <= date_to:
        yield extract_year_month(current_date)
        current_date = current_date + timedelta(days=32)


class PayrollTaxInfo(models.Model):
    _name = 'hr.tax.info'
    _inherit = 'mail.thread'
    _description = 'Payroll Tax Information'
    
    def _get_years(self):
        current_year = nepali_datetime.date.from_datetime_date(
            fields.Date.today()).year
        years = [(str(year), str(year))
                for year in range(current_year - 5, current_year + 5)]
        return years

    name = fields.Char(string='Name', required=True)
    active = fields.Boolean(string='Active', default=True)
    fiscal_year_id = fields.Many2one(
        'account.fiscal.year', 'Fiscal Year', required=True)
    year_selection = fields.Selection(selection='_get_years', string="Year")
    month_selection = fields.Selection(
        [
            ('1', 'Baishakh'), ('2', 'Jestha'), ('3', 'Asar'), ('4', 'Shrawan'),
            ('5', 'Bhadra'), ('6', 'Aswin'), ('7', 'Kartik'), ('8', 'Mangsir'),
            ('9', 'Poush'), ('10', 'Magh'), ('11', 'Falgun'), ('12', 'Chaitra')
        ], string="Month")
    is_dashain_batch = fields.Boolean(default=False, string="Is Dashain")
    contract_id = fields.Many2one(
        'hr.contract', string='Contract', tracking=True)
    contract_ref_id = fields.Many2one(
        'hr.contract', string='Contract Reference', tracking=True)
    employee_id = fields.Many2one(
        'hr.employee', string='Employee', tracking=True)
    marital_status = fields.Selection(
        related='employee_id.marital', store=True)
    gender = fields.Selection(
        related='employee_id.gender', store=True)
    company_id = fields.Many2one(
        'res.company', string='Company', related='employee_id.company_id', store=True)
    currency_id = fields.Many2one(
        'res.currency', string='Currency', default=lambda self: self.env.company.currency_id)
    tax_slab_id = fields.Many2one(
        'tax.slab', string='Tax Slab', required=True, tracking=True)
    total_cit_fund = fields.Monetary(
        string='Total CIT Fund', readonly=True, tracking=True)
    total_pf_amount = fields.Monetary(
        string='Total PF Amount (20%)', readonly=True, tracking=True)
    total_gratuity_amount = fields.Monetary(
        string='Total Gratuity Amount', readonly=True, tracking=True)
    total_insurance_amount = fields.Monetary(
        string='Total Insurance Amount', readonly=True, tracking=True)
    total_ssf_amount = fields.Monetary(
        string='Total SSF Amount', readonly=True, tracking=True)
    total_retirement_fund = fields.Monetary(
        string='Total Retirement Fund', readonly=True, tracking=True)
    total_earning_estimated = fields.Monetary(
        string='Total Estimated Salary', readonly=True, tracking=True)
    total_earning_real = fields.Monetary(
        string='Total Gross Salary', readonly=True, tracking=True)
    insurance_premium = fields.Monetary(
        string='Insurance Premium', readonly=True, tracking=True)
    medical_insurance = fields.Monetary(
        string='Medical Insurance', readonly=True, tracking=True)
    total_deduction = fields.Monetary(
        string='Total Deduction', readonly=True, tracking=True)
    net_taxable_salary = fields.Monetary(
        string='Net Taxable Salary', readonly=True, tracking=True)
    tax_line_ids = fields.One2many(
        'hr.tax.line', 'tax_info_id', string='Tax Lines')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('running', 'Running'),
        ('done', 'Closed')
    ], string='Status', index=True, readonly=True, copy=False, default='draft')
    tax_adjustment_ids = fields.One2many(
        'hr.tax.adjust', 'tax_info_id', string='Tax Adjustments')
    total_tax_paid = fields.Monetary(
        string='Total Tax Paid', readonly=True, tracking=True)
    net_liability = fields.Monetary(
        string='Net Liability', readonly=True)
    remaining_pay = fields.Monetary(
        string='Remaining Pay', readonly=True)
    remaining_months = fields.Integer(
        string='Remaining Months', readonly=True)
    tax_history_ids = fields.One2many(
        'hr.tax.history', 'tax_info_id', string='Tax History')
    total_tax = fields.Monetary(string='Total Tax', readonly=True,
                                compute='_compute_net_tax', store=True, tracking=True)
    total_tds = fields.Monetary(string='Total TDS', readonly=True,
                                compute='_compute_net_tax', store=True, tracking=True)
    total_sst = fields.Monetary(string='Total SST', readonly=True,
                                compute='_compute_net_tax', store=True, tracking=True)
    tds_this_month = fields.Monetary(
        string='TDS This Month', compute='_compute_net_tax', store=True, tracking=True)
    sst_this_month = fields.Monetary(
        string='SST This Month', compute='_compute_net_tax', store=True, tracking=True)

    @api.depends('tax_adjustment_ids')
    def _compute_net_tax(self):
        for tax_info in self:
            if tax_info.state != 'done':
                tax_info.total_tax = sum(
                    line.net_liability for line in tax_info.tax_adjustment_ids)
                tax_info.total_sst = sum(
                    line.one_percent_sst for line in tax_info.tax_adjustment_ids)
                tax_info.total_tds = sum(
                    line.total_tds for line in tax_info.tax_adjustment_ids)
                tax_info.sst_this_month = sum(
                    line.sst_this_month for line in tax_info.tax_adjustment_ids)
                tax_info.tds_this_month = sum(
                    line.tds_this_month for line in tax_info.tax_adjustment_ids)

    def unlink(self):
        for tax_info in self:
            if tax_info.state != 'draft':
                raise UserError(
                    _('You cannot delete a taxbook which is not in draft state!'))
        return super(PayrollTaxInfo, self).unlink()

    def close_taxbook(self):
        self.write({'state': 'done'})

    def update_amount(self):
        for tax_info in self:
            if tax_info.state != 'done':
                # Calculate total earnings, PF, gratuity, insurance, CIT fund, SSFR
                tax_info.total_earning_estimated = sum(
                    line.estimated_salary for line in tax_info.tax_line_ids)
                tax_info.total_earning_real = sum(
                    line.gross_salary for line in tax_info.tax_line_ids)
                tax_info.total_pf_amount = sum(
                    line.pf_amount * 2 for line in tax_info.tax_line_ids)
                tax_info.total_gratuity_amount = sum(
                    line.gratuity_amount for line in tax_info.tax_line_ids)
                tax_info.total_insurance_amount = sum(
                    line.ins_amount for line in tax_info.tax_line_ids)
                tax_info.total_cit_fund = sum(
                    line.cit_amount for line in tax_info.tax_line_ids)
                tax_info.total_ssf_amount = sum(
                    line.ssf_amount for line in tax_info.tax_line_ids)

                # Calculate total retirement fund
                total_retirement_fund = tax_info.total_pf_amount + \
                    tax_info.total_gratuity_amount + tax_info.total_insurance_amount + \
                    tax_info.total_cit_fund 

                # Define tax percentage and maximum SSF/CIT deduction threshold
                tax_percentage = 33 / 100
                maximum_ssf_cit_deduction = min(
                    tax_info.total_earning_real * tax_percentage, tax_info.company_id.maximum_deduction_threshold)

                # Calculate total retirement fund considering maximum SSF/CIT deduction threshold
                tax_info.total_retirement_fund = min(
                    total_retirement_fund, maximum_ssf_cit_deduction)

                # Calculate insurance premium and total deduction
                tax_info.insurance_premium = min(
                    tax_info.company_id.maximum_insurance_premium, tax_info.contract_id.insurance_premium)
                tax_info.medical_insurance = min(
                    tax_info.company_id.maximum_medical_insurance, tax_info.contract_id.medical_insurance)
                tax_info.total_deduction = tax_info.insurance_premium + tax_info.medical_insurance + \
                    tax_info.total_retirement_fund

                # Calculate net taxable salary
                # tax_info.net_taxable_salary = tax_info.total_earning_real - tax_info.total_deduction
                tax_info.net_taxable_salary = tax_info.total_earning_real - tax_info.insurance_premium - tax_info.medical_insurance

    def compute_tax_sheets(self):
        """Compute tax sheets based on contract and fiscal year."""
        for tax_info in self:
            if tax_info.contract_id and tax_info.state != 'done':
                if tax_info.fiscal_year_id:
                    # Delete existing tax lines that are not confirmed
                    tax_info.tax_line_ids.filtered(
                        lambda line: line.state != 'confirmed').unlink()

                    lst = []
                    contract_start_date = nepali_datetime.date.from_datetime_date(
                        tax_info.contract_id.date_start)
                    contract_end_date = nepali_datetime.date.from_datetime_date(
                        tax_info.contract_id.date_end) if tax_info.contract_id.date_end else None
                    start_date = nepali_datetime.date.from_datetime_date(
                        tax_info.fiscal_year_id.date_from)
                    end_date = nepali_datetime.date.from_datetime_date(
                        tax_info.fiscal_year_id.date_to)
                    # Generating tax lines based on contract start date and fiscal year
                    if contract_start_date < start_date:
                        for year, month in iterate_months(start_date, end_date):
                            if not tax_info.tax_line_ids.filtered(lambda line: line.month_selection == str(month) and line.year_selection == str(year)):
                                data = tax_info._prepare_tax_line_data(
                                    year, month)
                                lst.append(data)
                    elif start_date <= contract_start_date <= end_date:
                        for year, month in iterate_months(start_date, end_date):
                            if not tax_info.tax_line_ids.filtered(lambda line: line.month_selection == str(month) and line.year_selection == str(year)):
                                if contract_start_date.year == year:
                                    if month < contract_start_date.month:
                                        data = tax_info._prepare_tax_line_data(
                                            year, month, zero_data=True)
                                        lst.append(data)
                                    else:
                                        data = tax_info._prepare_tax_line_data(
                                            year, month)
                                        lst.append(data)
                                elif contract_start_date.year < year:
                                    data = tax_info._prepare_tax_line_data(
                                        year, month)
                                    lst.append(data)
                                elif contract_start_date.year > year:
                                    data = tax_info._prepare_tax_line_data(
                                        year, month, zero_data=True)
                                    lst.append(data)

                    HrTaxLines = self.env['hr.tax.line']
                    # Creating tax lines
                    for data in lst:
                        HrTaxLines.create(data)

                    if contract_end_date and start_date <= contract_end_date <= end_date:
                        month_end = contract_end_date.month
                        year_end = contract_end_date.year

                        for line in tax_info.tax_line_ids:
                            if ((int(line.month_selection) > month_end and int(line.year_selection) == year_end) or int(line.year_selection) > year_end):
                                line.update({
                                    'estimated_salary': 0.0,
                                    'gross_salary': 0.0,
                                    'pf_amount': 0.0,
                                    'gratuity_amount': 0.0,
                                    'ins_amount': 0.0,
                                    'cit_amount': 0.0,
                                    'ssf_amount': 0.0,
                                    'state': 'confirmed'
                                })
                    # Update amounts and change state
                    tax_info.update_amount()
                    tax_info.state = 'running'

    def _prepare_tax_line_data(self, year, month, zero_data=False):
        """Prepare data for creating tax line."""
        data = {
            'year_selection': str(year),
            'month_selection': str(month),
            'tax_info_id': self.id
        }
        if not zero_data:
            data.update({
                'estimated_salary': self.contract_id.wage - 2 * self.contract_id.pf_contribution - self.contract_id.gratuity_amount - self.contract_id.cit_contribution,
                'gross_salary': self.contract_id.wage - 2 * self.contract_id.pf_contribution - self.contract_id.gratuity_amount - self.contract_id.cit_contribution,
                'pf_amount': self.contract_id.pf_contribution,
                'gratuity_amount': self.contract_id.gratuity_amount,
                'ins_amount': self.contract_id.ins_contribution,
                'ssf_amount': self.contract_id.ssf_contribution,
                'cit_amount': self.contract_id.cit_contribution,
            })
        else:
            data.update({
                'estimated_salary': 0.0,
                'gross_salary': 0.0,
                'pf_amount': 0.0,
                'gratuity_amount': 0.0,
                'ins_amount': 0.0,
                'ssf_amount': 0.0,
                'cit_amount': 0.0,
                'state': 'confirmed'
            })
        return data

    def calculate_tax(self):
        for tax_info in self:
            # Check if the tax information is not in 'done' state
            if tax_info.state != 'done':
                # Check for resignation
                resignation = self.env['hr.resignation'].sudo().search([('employee_id', '=', tax_info.employee_id.id), ('state', '=', 'approved')], limit=1)
                if resignation:
                    start_date = nepali_datetime.date.from_datetime_date(tax_info.fiscal_year_id.date_from)
                    end_date = nepali_datetime.date.from_datetime_date(tax_info.fiscal_year_id.date_to)
                    approved_revealing_date = nepali_datetime.date.from_datetime_date(resignation.approved_revealing_date) if resignation.approved_revealing_date else None
                    if approved_revealing_date and start_date <= approved_revealing_date <= end_date:
                        month_end = resignation.approved_revealing_date.month
                        year_end = resignation.approved_revealing_date.year

                        for line in tax_info.tax_line_ids:
                            if ((int(line.month_selection) > month_end and int(line.year_selection) == year_end) or int(line.year_selection) > year_end) and line.state != 'confirmed':
                                line.update({
                                    'estimated_salary': 0.0,
                                    'gross_salary': 0.0,
                                    'pf_amount': 0.0,
                                    'gratuity_amount': 0.0,
                                    'ins_amount': 0.0,
                                    'cit_amount': 0.0,
                                    'ssf_amount': 0.0
                                })
                # Check if the current tax batch is a Dashain batch
                if tax_info.is_dashain_batch:
                    # If it's a Dashain batch, include all months in the totals
                    # Calculate total tax paid (liability from all months)
                    total_tax_paid = sum(
                        line.liability_this_month
                        for line in tax_info.tax_history_ids
                    )
                    # Calculate total SST paid (from all months)
                    total_sst_paid = sum(
                        line.sst_this_month
                        for line in tax_info.tax_history_ids
                    )
                    # Calculate total TDS paid (from all months)
                    total_tds_paid = sum(
                        line.tds_this_month
                        for line in tax_info.tax_history_ids
                    )
                else:
                    # If it's NOT a Dashain batch, exclude the current month from totals
                    # Calculate total tax paid, excluding the current month
                    total_tax_paid = sum(
                        line.liability_this_month
                        for line in tax_info.tax_history_ids
                        if line.month_selection != tax_info.month_selection
                    )
                    # Calculate total SST paid, excluding the current month
                    total_sst_paid = sum(
                        line.sst_this_month
                        for line in tax_info.tax_history_ids
                        if line.month_selection != tax_info.month_selection
                    )
                    # Calculate total TDS paid, excluding the current month
                    total_tds_paid = sum(
                        line.tds_this_month
                        for line in tax_info.tax_history_ids
                        if line.month_selection != tax_info.month_selection
                    )
                # Count the number of tax history records
                # If Dashain batch, include all months
                # Else, exclude the current month
                if tax_info.is_dashain_batch:
                    history_count = len(tax_info.tax_history_ids)
                else:
                    history_count = sum(
                        1 for line in tax_info.tax_history_ids
                        if line.month_selection != tax_info.month_selection
                    )
                
                # Calculate total number of months
                total_month = len(tax_info.tax_line_ids.filtered(lambda l: l.estimated_salary != 0.0 and l.gross_salary != 0.0))
                dashain_month = len(tax_info.tax_line_ids.filtered(lambda l: l.is_dashain_batch))
                # Calculate remaining months
                month_rem = max(total_month - history_count - dashain_month, 1)

                # Remove existing tax adjustments
                tax_info.tax_adjustment_ids.unlink()

                # Check if the employee in the contract matches the tax-book employee
                if tax_info.employee_id.id != tax_info.contract_id.employee_id.id:
                    raise UserError(
                        _('Contract employee and tax-book employee must be the same!'))

                # Define tax brackets and thresholds for income tax
                tax_slab = tax_info.tax_slab_id
                tax_brackets = [(bracket.threshold, bracket.bracket_selection) if not bracket.is_highest_bracket else (
                    float('inf'), bracket.bracket_selection) for bracket in tax_slab.tax_bracket_ids]

                # Sort the tax brackets based on threshold
                tax_brackets.sort(key=lambda x: x[0])

                # Calculate net income
                net_income = tax_info.net_taxable_salary

                # Initialize variables for tax deductions
                one_percent_sst = 0.0
                ten_percent_tds = 0.0
                twenty_percent_tds = 0.0
                thirty_percent_tds = 0.0
                thirty_six_percent_tds = 0.0
                thirty_nine_percent_tds = 0.0

                # Calculate SST and TDS for each tax bracket
                remaining_income = net_income
                for i, (threshold, bracket) in enumerate(tax_brackets):
                    if remaining_income <= 0:
                        break
                    bracket = float(bracket)
                    min_threshold = 0 if i == 0 else tax_brackets[i - 1][0]
                    max_threshold = threshold

                    taxable_amount = min(
                        remaining_income, max_threshold - min_threshold)
                    tax_amount = taxable_amount * bracket

                    # Distribute tax deductions based on tax brackets
                    if bracket == 0.01:
                        one_percent_sst += tax_amount
                    elif bracket == 0.10:
                        ten_percent_tds += tax_amount
                    elif bracket == 0.20:
                        twenty_percent_tds += tax_amount
                    elif bracket == 0.30:
                        thirty_percent_tds += tax_amount
                    elif bracket == 0.36:
                        thirty_six_percent_tds += tax_amount
                    elif bracket == 0.39:
                        thirty_nine_percent_tds += tax_amount

                    remaining_income -= taxable_amount

                if tax_info.contract_id.retirement_fund_enrollment == 'ssf':
                    one_percent_sst = 0.0

                # Calculate total TDS and total tax liability
                total_tds = ten_percent_tds + twenty_percent_tds + \
                    thirty_percent_tds + thirty_six_percent_tds + thirty_nine_percent_tds
                total_tax_liability = total_tds + one_percent_sst
                net_liability = total_tax_liability
                female_rebate = 0.0

                # Apply female rebate if enabled and applicable
                if tax_info.company_id.enable_female_rebate and tax_info.gender == 'female' and tax_info.marital == 'single':
                    female_rebate = total_tax_liability * 10 / 100
                    net_liability = total_tax_liability - female_rebate
                    sst_rebate_amount = one_percent_sst * 10 / 100
                    tds_rebate_amount = total_tds * 10 / 100
                    one_percent_sst -= sst_rebate_amount
                    total_tds -= tds_rebate_amount

                # Calculate monthly values
                sst_this_month = (
                    max(0, one_percent_sst - total_sst_paid) / month_rem)
                tds_this_month = (
                    max(0, total_tds - total_tds_paid) / month_rem)
                liability_this_month = (
                    max(0, net_liability - total_tax_paid) / month_rem)

                # Create tax adjustment records
                HrTaxAdjust = self.env['hr.tax.adjust']
                HrTaxAdjust.create({
                    'year_selection': tax_info.year_selection,
                    'month_selection': tax_info.month_selection,
                    'one_percent_sst': one_percent_sst,
                    'ten_percent_tds': ten_percent_tds,
                    'twenty_percent_tds': twenty_percent_tds,
                    'thirty_percent_tds': thirty_percent_tds,
                    'thirty_six_percent_tds': thirty_six_percent_tds,
                    'thirty_nine_percent_tds': thirty_nine_percent_tds,
                    'total_tds': total_tds,
                    'total_tax_liability': total_tax_liability,
                    'female_rebate': female_rebate,
                    'net_liability': net_liability,
                    'sst_this_month': sst_this_month,
                    'tds_this_month': tds_this_month,
                    'liability_this_month': liability_this_month,
                    'tax_info_id': tax_info.id
                })
                tax_info._compute_net_tax()

    def calculate_tax_paid(self):
        for tax_info in self.filtered(lambda x: x.state != 'done'):
            for line in tax_info.tax_adjustment_ids:
                if not tax_info.is_dashain_batch:
                    # Check if the tax adjustment record has a corresponding history record
                    existing_tax_history = self.env['hr.tax.history'].search([('year_selection', '=', line.year_selection), (
                        'month_selection', '=', line.month_selection), ('tax_info_id', '=', tax_info.id)], limit=1)
                    # If no history record exists and the adjustment is for the current month, create a new history record
                    if not existing_tax_history and line.month_selection == tax_info.month_selection:
                        self.env['hr.tax.history'].create({
                            'year_selection': line.year_selection,
                            'month_selection': line.month_selection,
                            'one_percent_sst': line.one_percent_sst,
                            'ten_percent_tds': line.ten_percent_tds,
                            'twenty_percent_tds': line.twenty_percent_tds,
                            'thirty_percent_tds': line.thirty_percent_tds,
                            'thirty_six_percent_tds': line.thirty_six_percent_tds,
                            'thirty_nine_percent_tds': line.thirty_nine_percent_tds,
                            'total_tds': line.total_tds,
                            'total_tax_liability': line.total_tax_liability,
                            'female_rebate': line.female_rebate,
                            'net_liability': line.net_liability,
                            'sst_this_month': line.sst_this_month,
                            'tds_this_month': line.tds_this_month,
                            'liability_this_month': line.liability_this_month,
                            'tax_info_id': tax_info.id
                        })
                    # If history record exists, update it with the values from the adjustment
                    elif existing_tax_history:
                        existing_tax_history.write({
                            'one_percent_sst': line.one_percent_sst,
                            'ten_percent_tds': line.ten_percent_tds,
                            'twenty_percent_tds': line.twenty_percent_tds,
                            'thirty_percent_tds': line.thirty_percent_tds,
                            'thirty_six_percent_tds': line.thirty_six_percent_tds,
                            'thirty_nine_percent_tds': line.thirty_nine_percent_tds,
                            'total_tds': line.total_tds,
                            'total_tax_liability': line.total_tax_liability,
                            'female_rebate': line.female_rebate,
                            'net_liability': line.net_liability,
                            'sst_this_month': line.sst_this_month,
                            'tds_this_month': line.tds_this_month,
                            'liability_this_month': line.liability_this_month,
                        })

            # Calculate remaining months
            history_count = len(tax_info.tax_history_ids)
            total_month = len(tax_info.tax_line_ids.filtered(lambda l: l.estimated_salary != 0.0 and l.gross_salary != 0.0))
            dashain_month = len(tax_info.tax_line_ids.filtered(lambda l: l.is_dashain_batch))
            tax_info.remaining_months = max(total_month - history_count - dashain_month, 0)

            # Calculate total tax paid
            tax_info.total_tax_paid = sum(
                line.liability_this_month for line in tax_info.tax_history_ids)

            # Calculate net liability
            tax_info.net_liability = tax_info.tax_history_ids[-1].net_liability if tax_info.tax_history_ids else 0.0

            # Calculate remaining payment
            tax_info.remaining_pay = max(
                tax_info.net_liability - tax_info.total_tax_paid, 0.0)
