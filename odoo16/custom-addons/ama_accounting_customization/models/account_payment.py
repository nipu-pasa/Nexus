# -*- coding: utf-8 -*-
from odoo import fields, models, _, api

class AccountPayment(models.Model):
    _inherit = 'account.payment'


    company_currency_id_cust = fields.Many2one('res.currency',string='Currency', default=lambda self: self.env.company.currency_id.id)
    curr_symbol = fields.Char(related='company_currency_id_cust.symbol')
    balance_cust = fields.Monetary('Member Balance',compute ='_get_partner_balance', currency_field='company_currency_id_cust')
    active_npr_curr = fields.Many2one('res.currency', compute ='_get_currency')
    npr_rate = fields.Float(related='active_npr_curr.rate')
    active_anp_curr = fields.Many2one('res.currency', compute ='_get_currency')
    anp_curr = fields.Monetary('ANP',compute ='_get_balance', currency_field='active_anp_curr')
    anp_rate = fields.Float(related='active_anp_curr.rate')
    npr_curr = fields.Monetary('NPR',compute ='_get_balance', currency_field='active_npr_curr')
    responsible_user_id = fields.Many2one('hr.employee', string='Responsible')

    partner_id = fields.Many2one(
        comodel_name='res.partner',
        string="Customer/Vendor",
        store=True, readonly=False, ondelete='restrict',
        compute='_compute_partner_id',
        # domain="[('free_member','=',True)]",
        domain="[]",
        tracking=True,
        check_company=True)


    @api.onchange('journal_id')
    def _operation_onchange_journal(self):
        res = {}
        res['domain'] = {'journal_id':
                         ['|', ('branch_id', '=', False),
                          ('branch_id', '=', self.env.user.branch_id.id),
                          ('type', 'in', ['cash', 'bank'])]}
        return res
    

    @api.onchange('partner_id')
    def _operation_onchange_partner_id(self):
        res = {}
        if self.payment_type == 'inbound':
            res['domain'] = {'partner_id':[('free_member','=',True)]}
            return res
        else:
            res['domain'] = {'partner_id':[('free_member','!=',True)]}
            return res
    

    @api.depends('partner_id','partner_id.credit','partner_id.debit')
    def _get_partner_balance(self):
        for rec in self:
            bal = 0
            bal =  rec.partner_id.credit - rec.partner_id.debit
            rec.balance_cust =  bal
            rec.npr_curr = rec._get_conversion_amount(rec, bal, rec.active_npr_curr.rate)
            rec.anp_curr = rec._get_conversion_amount(rec, bal, rec.active_anp_curr.rate)


    def _get_conversion_amount(self,rec, bal, rate):
            if rec.active_npr_curr and rec.company_id.currency_id.name == 'USD':
                return rate * bal
            else:
                 return 0.0

    @api.depends('partner_id','partner_id.credit','partner_id.debit')
    def _get_currency(self):
        for rec in self:
            currency = self.env['res.currency']
            npr = currency.search([('name','=', 'NPR')])
            anp = currency.search([('name','=', 'ANP')])
            rec.active_npr_curr = npr.id if npr else False
            rec.active_anp_curr = anp.id if anp else False


        
