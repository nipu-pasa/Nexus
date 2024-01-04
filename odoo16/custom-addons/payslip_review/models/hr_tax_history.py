from odoo import fields, models, api, _

class PayrollTaxAdjustments(models.Model):
    _name = 'hr.tax.adjust'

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
    on_pr = fields.Monetary('1% SST')
    tn_pr = fields.Monetary('10% TDS')
    tw_pr = fields.Monetary('20% TDS')
    th_pr = fields.Monetary('30% TDS')
    thx_pr = fields.Monetary('36% TDS')
    thn_pr = fields.Monetary('39% TDS')
    total_tds = fields.Monetary('Total TDS')
    total_tax_liab = fields.Monetary('Total Tax Liab')
    fem_reb = fields.Monetary('Female Rebate(10%)')
    net_liab = fields.Monetary('Net Liab')
    sst_this_month = fields.Monetary('SST This Month')
    tds_this_month = fields.Monetary('TDS This Month')
    liab_this_month = fields.Monetary('Liab This Month')
    sal_type = fields.Selection([
        ('reg', 'Regular'),
        ('var', 'Variable'),
    ], string='Type', index=True, readonly=True, copy=False, default='reg')

    currency_id = fields.Many2one('res.currency', string='Currency')
    tax_line_id = fields.Many2one('hr.tax.info', string='Tax Info Id')


class PayrollTaxAdjust(models.Model):
    _name = 'hr.tds.adjust'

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
    tds_adj = fields.Monetary('TDS Adjust')
    currency_id = fields.Many2one('res.currency', string='Currency')
    tax_line_id = fields.Many2one('hr.tax.info', string='Tax Info Id')


class PayrollTaxHistory(models.Model):
    _name = 'hr.tax.history'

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
    on_pr = fields.Monetary('1% SST')
    tn_pr = fields.Monetary('10% TDS')
    tw_pr = fields.Monetary('20% TDS')
    th_pr = fields.Monetary('30% TDS')
    thx_pr = fields.Monetary('36% TDS')
    thn_pr = fields.Monetary('39% TDS')
    total_tds = fields.Monetary('Total TDS')
    total_tax_liab = fields.Monetary('Total Tax Liab')
    fem_reb = fields.Monetary('Female Rebate(10%)')
    net_liab = fields.Monetary('Net Liab')
    liab_this_month = fields.Monetary('Liab This Month')
    tds_adj = fields.Monetary('TDS Adjust')
    net_liab_this_month = fields.Monetary(
        'Net Liab This Month')
    currency_id = fields.Many2one('res.currency', string='Currency')
    tax_history_id = fields.Many2one('hr.tax.info', string='Tax history Id')
