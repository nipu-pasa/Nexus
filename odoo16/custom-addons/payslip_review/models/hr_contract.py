from odoo import fields, models, api, _
from datetime import date
from odoo import exceptions
from dateutil.relativedelta import relativedelta
import calendar

# import logging
# _logger = logging.getLogger(__name__)


class PayrollInheritContract(models.Model):
    _inherit = 'hr.contract'

    @api.depends('wage')
    def _compute_all(self):
        for rec in self:
            if rec.wage:
                rec.basic_sal = rec.wage * 0.65
                rec.comm_allow = rec.wage * 0.05
                rec.trans_allow = rec.wage * 0.06
                rec.da_allow = rec.wage - rec.basic_sal - rec.comm_allow - rec.trans_allow
                rec.pf_cmp = rec.basic_sal * 0.10
                rec.gratuity = rec.basic_sal * 0.0833
                rec.lip = rec.basic_sal * 0.0167

    @api.depends('basic_sal')
    def _compute_hr_sal(self):
        for rec in self:
            per_hr_sal = (rec.basic_sal / 30 / 8) if rec.basic_sal else 0.0
            rec.per_hr_sal = per_hr_sal

    @api.depends('date_start', 'employee_id.job_id')
    def _compute_is_prob(self):
        for rec in self:
            rec.end_prob_date = rec.date_start
            probation_months = 3 if rec.employee_id.job_id.name != 'Graphic Designer' else 6
            rec.end_prob_date += relativedelta(months=+probation_months)
            rec.end_prob_date = rec.end_prob_date.replace(
                day=calendar.mdays[rec.end_prob_date.month])
            rec.end_prob_month = str(rec.end_prob_date.month)
            rec.act_end_prob_date = rec.date_start + \
                relativedelta(months=+probation_months)
            if rec.employee_id.job_id.name in ['Data Entry (Part Time)', 'Intern'] or rec.act_end_prob_date > date.today():
                rec.is_prob = True
            else:
                rec.is_prob = False

    def update_probation(self):
        for rec in self:
            if rec.is_prob and rec.act_end_prob_date:
                if rec.employee_id.job_id.name in ['Data Entry (Part Time)', 'Intern'] or rec.act_end_prob_date > fields.Date.today():
                    rec.is_prob = True
                else:
                    rec.is_prob = False

    basic_sal = fields.Monetary('Basic Salary', compute='_compute_all', store=True,  track_visibility="onchange")
    da_allow = fields.Monetary('Dearness Allownce', compute='_compute_all',
                               store=True, track_visibility="onchange")
    comm_allow = fields.Monetary('Communication Allownce', compute='_compute_all',
                                 store=True, track_visibility="onchange")
    trans_allow = fields.Monetary('Transportation Allownce', compute='_compute_all',
                                  store=True, track_visibility="onchange")
    pf_cmp = fields.Monetary('PF(10%)', compute='_compute_all', store=True, track_visibility="onchange")
    gratuity = fields.Monetary('Gratuity(8.33%)', compute='_compute_all', store=True, track_visibility="onchange")
    lip = fields.Monetary('Insurance(1.67%)', compute='_compute_all',
                          store=True, track_visibility="onchange")
    per_hr_sal = fields.Monetary('Hourly Basic', compute='_compute_hr_sal', store=True, track_visibility="onchange")
    fes_allow = fields.Monetary('Dashain Allowance', track_visibility="onchange")
    total_lip = fields.Monetary('Life Insurance Premium', store=True, track_visibility='always')
    tax_book_id = fields.Many2one(
        'hr.tax.info', string='Related TAX Book', track_visibility="onchange", readonly=True)

    cit = fields.Monetary('CIT', track_visibility="onchange")
    ssfr = fields.Monetary('SSFR', track_visibility="onchange")

    is_prob = fields.Boolean('Is Under Probation?', compute='_compute_is_prob',
                             track_visibility="onchange", required=True)

    end_prob_date = fields.Date(string="Probation End Date",
                                compute='_compute_is_prob', required=True, track_visibility='onchange')
    act_end_prob_date = fields.Date(string="Actual Probation End Date",
                                    compute='_compute_is_prob', required=True, track_visibility='onchange')
    increase_line_ids = fields.One2many('sal.increase.line', 'contract_id')
    tax_book_seq = fields.Integer(default=1)
    tax_book_count = fields.Integer(
        compute="_compute_tax_book_count", store=True)
    job_id = fields.Many2one(
        'hr.job', related="employee_id.job_id", readonly=False, related_sudo=False)

    end_prob_month = fields.Selection(
        [
            ('1', 'Janurary'),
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
            ('12', 'December')
        ], string="Probation End Month", compute='_compute_is_prob', required=True, track_visibility='onchange')

    join_month = fields.Selection(
        [
            ('1', 'Janurary'),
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
            ('12', 'December')
         ], string="Month of Joining", required=True, track_visibility='onchange')

    @api.depends('date_start')
    def _compute_join_month(self):
        for rec in self:
            if rec.date_start:
                rec.join_month = str(rec.date_start.month)
            else:
                rec.join_month = False

    @api.depends('tax_book_id')
    def _compute_tax_book_count(self):
        for rec in self:
            rec.tax_book_count = self.env['hr.tax.info'].search_count(
                [('contract_ref_id', '=', rec.id)])

    def action_tax_book_history(self):
        self.ensure_one()
        return {
            'name': _('Tax Book History'),
            'view_mode': 'tree,form',
            'res_model': 'hr.tax.info',
            'domain': [('contract_ref_id', '=', self.id)],
            'res_id': self.id,
            'type': 'ir.actions.act_window',
        }

    def create_taxbook(self):
        for rec in self:
            if not rec.employee_id:
                raise exceptions.Warning(_("Employee ID is not defined"))

            if self.env['hr.tax.info'].search([('contract_id', '=', rec.id)]):
                raise exceptions.Warning(_("Taxbook Already Exists"))

            t_obj = self.env['hr.tax.info'].create({
                'contract_id': rec.id,
                'contract_ref_id': rec.id,
                'name': rec.name,
                'employee_id': rec.employee_id.id,
            })

            if t_obj:
                t_obj.compute_tax_sheets()
                rec.tax_book_id = t_obj.id
                rec.state = 'open'

    def _create_or_update_taxbook(self, rec):
        r_obj = self.env['hr.tax.info'].search([('contract_id', '=', rec.id)])

        if not r_obj:
            name = rec.name

            t_obj = self.env['hr.tax.info'].create({
                'contract_id': rec.id,
                'contract_ref_id': rec.id,
                'name': name,
                'employee_id': rec.employee_id.id,
            })

            if t_obj:
                t_obj.compute_tax_sheets()
                rec.tax_book_id = t_obj.id
                rec.state = 'open'
        else:
            r_obj.write({
                'contract_id': False,
                'name': rec.name + ' ({})'.format(rec.tax_book_seq),
                'contract_ref_id': rec.id,
                'state': 'done'
            })
            rec.tax_book_seq += 1
            t_obj = self.env['hr.tax.info'].create({
                'contract_id': rec.id,
                'contract_ref_id': rec.id,
                'name': rec.name,
                'employee_id': rec.employee_id.id,
            })

            if t_obj:
                t_obj.compute_tax_sheets()
                rec.tax_book_id = t_obj.id
                rec.state = 'open'

    def update_taxbook(self):
        for rec in self:
            if not rec.employee_id:
                raise exceptions.Warning(_("Employee ID is not defined"))

            self._create_or_update_taxbook(rec)
