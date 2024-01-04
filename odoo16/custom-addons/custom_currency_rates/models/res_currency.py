# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class ResCurrency(models.Model):
    _inherit = 'res.currency'

    parent_currency = fields.Many2one('res.currency', string="Parent Currency", help="Adding +2 in company rate")
    added_rate = fields.Float(
        digits=0,
        string='Added Extra Rate',
        default=False
    )
    child_curency_ids = fields.One2many('res.currency','parent_currency')

    @api.onchange('parent_currency')
    def _onchange_parent_currency(self):
        parent_currency_id = self.parent_currency

        lines_data = [fields.Command.clear()]
        lines_data += [
            fields.Command.create(
            {
                'name': line.name,
                'rate':line.rate,
            })
            for line in parent_currency_id.rate_ids if parent_currency_id.rate_ids
        ]
        self.rate_ids = lines_data

    # @api.onchange('added_rate')
    # def _onchange_added_rate(self):
    #     for line in self.rate_ids:
    #         last_rate = self.env['res.currency.rate']._get_last_rates_for_companies(self.company_id | self.env.company)
    #         company = self.company_id or self.env.company
    #         line.company_rate = (line.rate or line._get_latest_rate().rate or 1.0) / last_rate[company] + self.added_rate

    
class ResCurrencyRate(models.Model):
    _inherit = 'res.currency.rate'

    company_rate = fields.Float(
        digits=0,
        compute="_compute_company_rate",
        inverse="_inverse_company_rate",
        group_operator="avg",
        help="The currency of rate 1 to the rate of the currency.",
        store=True
    )

    @api.depends('rate', 'name', 'currency_id', 'company_id', 'currency_id.rate_ids.rate')
    @api.depends_context('company')
    def _compute_company_rate(self):
        last_rate = self.env['res.currency.rate']._get_last_rates_for_companies(self.company_id | self.env.company)
        for currency_rate in self:
            company = currency_rate.company_id or self.env.company
            # currency_rate.company_rate = (currency_rate.rate or currency_rate._get_latest_rate().rate or 1.0) / last_rate[company]
            currency_rate.write({
                'company_rate' : (currency_rate.rate or currency_rate._get_latest_rate().rate or 1.0) / last_rate[company] + currency_rate.currency_id.added_rate
            })

    @api.model_create_multi
    def create(self, vals_list):
        res =  super().create(vals_list)
        for val in vals_list:
            currency_id =self.env['res.currency'].browse(val.get('currency_id'))
            if currency_id.child_curency_ids:
                for child in currency_id.child_curency_ids:
                    child.rate_ids.create({
                        'name': val.get('name'),
                        'rate': val.get('rate'),
                        'currency_id': child.id,
                    })
        return res


    

