from odoo import fields, models, api, _
from odoo.exceptions import UserError, ValidationError
from odoo.osv import expression
import nepali_datetime


class HrContract(models.Model):
    _inherit = 'hr.contract'

    # Basic Salary and Allowances
    basic_salary = fields.Monetary(
        'Basic Salary', required=True, tracking=True)
    dearness_allowance = fields.Monetary('Dearness Allowance', tracking=True)
    special_allowance = fields.Monetary('Special Allowance', tracking=True)
    other_allowance = fields.Monetary('Other Allowance', tracking=True)

    # Contributions and Deductions
    retirement_fund_enrollment = fields.Selection([
        ('ssf', 'SSF'),
        ('pf_gra', 'PF and Gratuity'),
    ], string="Retirement Fund Enrollment", default='pf_gra', tracking=True)
    pf_contribution = fields.Monetary(
        'Provident Fund (10%)', compute='_compute_salary_components', store=True, tracking=True)
    gratuity_amount = fields.Monetary(
        'Gratuity (8.33%)', compute='_compute_salary_components', store=True, tracking=True)
    ins_contribution = fields.Monetary(
        'Insurance (1.67%)', compute='_compute_salary_components', store=True, tracking=True)
    ssf_contribution = fields.Monetary(
        'SSF (31%)', compute='_compute_salary_components', store=True, tracking=True)
    cit_contribution = fields.Monetary(
        'Citizen Investment Trust (CIT)', digits=(16, 2), tracking=True)
    insurance_premium = fields.Monetary(
        'Insurance Premium', digits=(16, 2), tracking=True)
    medical_insurance = fields.Monetary(
        'Medical Insurance', digits=(16, 2), tracking=True)

    # Gross and Net Salary
    gross_salary = fields.Monetary(
        'Gross Salary', compute='_compute_salary_components', store=True, tracking=True)
    wage = fields.Monetary(
        'Total Salary (CTC)', compute='_compute_salary_components', required=False, store=True, tracking=True)
    hourly_salary = fields.Monetary(
        'Hourly Salary', compute='_compute_salary_components', store=True, tracking=True)

    # Tax Book Management
    tax_book_id = fields.Many2one(
        'hr.tax.info', string='Tax Book', tracking=True)
    tax_book_count = fields.Integer(
        compute='_compute_tax_book_count', store=True)
    tax_book_ids = fields.One2many(
        'hr.tax.info', 'contract_id', string='Tax Books')

    # Probation and Join Details
    under_probation = fields.Boolean(
        'Under Probation', default=False, tracking=True)
    probation_end_date = fields.Date(
        string="Probation End Date", compute='_compute_under_probation', store=True, tracking=True)
    probation_period = fields.Integer(
        string='Probation Period (in Months)', default=lambda self: self.env.company.probation_period)
    join_month = fields.Selection(
        [
            ('1', 'Baishakh'), ('2', 'Jestha'), ('3', 'Asar'), ('4', 'Shrawan'),
            ('5', 'Bhadra'), ('6', 'Aswin'), ('7', 'Kartik'), ('8', 'Mangsir'),
            ('9', 'Poush'), ('10', 'Magh'), ('11', 'Falgun'), ('12', 'Chaitra')
        ], string="Month of Joining", compute="_compute_join_month", store=True, tracking=True)

    # Fields for Exception case
    is_exception = fields.Boolean(string="Is Exception?", default=False)

    @api.depends('basic_salary', 'dearness_allowance', 'other_allowance', 'special_allowance', 'under_probation', 'is_exception')
    def _compute_salary_components(self):
        """Compute salary components based on Nepal regulations."""
        for contract in self:
            contract.pf_contribution = contract.gratuity_amount = contract.ins_contribution = contract.ssf_contribution = 0.0
            if contract.retirement_fund_enrollment and not contract.under_probation:
                contract.pf_contribution = contract.basic_salary * 0.10
                contract.gratuity_amount = contract.basic_salary * 0.0833
                contract.ins_contribution = contract.basic_salary * \
                    0.0167 if contract.retirement_fund_enrollment == 'ssf' else 0.0
                contract.ssf_contribution = contract.basic_salary * \
                    0.31 if contract.retirement_fund_enrollment == 'ssf' else 0.0
            contract.gross_salary = (contract.basic_salary or 0) + \
                (contract.dearness_allowance or 0) + \
                (contract.other_allowance or 0) + \
                (contract.special_allowance or 0)
            contract.wage = (contract.gross_salary or 0) + \
                (contract.pf_contribution or 0) + \
                (contract.gratuity_amount or 0) + \
                (contract.ins_contribution or 0)
            contract.hourly_salary = contract.gross_salary / 30 / \
                contract.resource_calendar_id.hours_per_day

    @api.depends('date_start')
    def _compute_join_month(self):
        for contract in self:
            join_month = nepali_datetime.date.from_datetime_date(
                contract.date_start).month
            contract.join_month = str(join_month)

    @api.onchange('state')
    def _onchange_state(self):
        for contract in self:
            if contract.state in ['close', 'cancel']:
                contract.is_exception = True

    @api.depends('date_start', 'probation_period')
    def _compute_under_probation(self):
        for contract in self:
            probation_period = contract.probation_period if contract.probation_period >= 0 else contract.company_id.probation_period
            if probation_period == 0:
                contract.under_probation = False
                contract.probation_end_date = False
            else:
                nep_start_date = nepali_datetime.date.from_datetime_date(
                    contract.date_start)
                nep_prob_end_year = nep_start_date.year + \
                    (nep_start_date.month + probation_period - 1) // 12
                nep_prob_end_month = (
                    nep_start_date.month + probation_period - 1) % 12 + 1
                nep_prob_end_day = nep_start_date.day if nep_start_date.day <= 30 else 30
                # Calculate the probation end date
                nep_prob_end_date = nepali_datetime.date(
                    nep_prob_end_year, nep_prob_end_month, nep_prob_end_day)

                contract.probation_end_date = nepali_datetime.date.to_datetime_date(
                    nep_prob_end_date)
                contract.under_probation = contract.probation_end_date > fields.Date.today()

    @api.constrains('employee_id', 'state', 'kanban_state', 'date_start', 'date_end')
    def _check_current_contract(self):
        """ Two contracts in state [incoming | open | close] cannot overlap """
        for contract in self.filtered(lambda c: (c.state not in ['draft', 'cancel'] or c.state == 'draft' and c.kanban_state == 'done') and c.employee_id):
            domain = [
                ('id', '!=', contract.id),
                ('employee_id', '=', contract.employee_id.id),
                ('company_id', '=', contract.company_id.id),
                '|',
                ('state', 'in', ['open']),
                '&',
                ('state', '=', 'draft'),
                ('kanban_state', '=', 'done')  # replaces incoming
            ]

            if not contract.date_end:
                start_domain = []
                end_domain = [
                    '|', ('date_end', '>=', contract.date_start), ('date_end', '=', False)]
            else:
                start_domain = [('date_start', '<=', contract.date_end)]
                end_domain = [
                    '|', ('date_end', '>', contract.date_start), ('date_end', '=', False)]

            domain = expression.AND([domain, start_domain, end_domain])
            if self.search_count(domain):
                raise ValidationError(
                    _(
                        'An employee can only have one contract at the same time. (Excluding Draft and Cancelled contracts).\n\nEmployee: %(employee_name)s',
                        employee_name=contract.employee_id.name
                    )
                )

    @api.depends('tax_book_ids')
    def _compute_tax_book_count(self):
        for contract in self:
            contract.tax_book_count = len(contract.tax_book_ids)

    def action_view_tax_book_history(self):
        self.ensure_one()
        return {
            'name': _('Tax Book History'),
            'view_mode': 'list,form',
            'res_model': 'hr.tax.info',
            'domain': ['|', ('contract_ref_id', '=', self.id), ('contract_id', '=', self.id)],
            'type': 'ir.actions.act_window',
        }
