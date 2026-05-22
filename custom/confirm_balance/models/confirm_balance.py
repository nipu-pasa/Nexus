from requests import request
from odoo.tools.float_utils import float_round as round
from odoo.exceptions import UserError
from odoo import api, fields, models, _
from datetime import datetime, time, date
from dateutil.relativedelta import relativedelta
from lxml import etree
import base64
import re
from odoo import tools
import calendar

import logging

_logger = logging.getLogger(__name__)


class ResCompanyStamp(models.Model):
    _inherit = 'res.company'
        
    company_stamp = fields.Binary('Company Stamp', store=True)
    company_signature = fields.Binary('Company Signature', store=True)
    
    
class ResUser(models.Model):
    _inherit="res.users"
    
    user_signature = fields.Binary('User Signature', type = 'binary' ,store=True)



class AppointmentReport(models.AbstractModel):
    _name = "report.confirm_balance.confirm_bal_report"
    _description = "Confirm Balance Report"
    
    

    def _compute_opening_balance(self,fy_id, rec, companies):
        opening_balance = 0.0
        opeinig_balance_str = ''
        cr1 = self.env.cr
        cr1.execute("""
                        SELECT COALESCE(SUM(l.debit - l.credit), 0) AS opening_bal
                        FROM account_move_line l
                        JOIN account_move m ON l.move_id = m.id
                        JOIN account_account a ON l.account_id = a.id
                        WHERE a.account_type IN ('asset_receivable', 'liability_payable')
                            AND m.state = 'posted'
                            AND l.partner_id = %s
                            AND l.date < %s
                            AND l.company_id IN %s
                    """, (rec.id, fy_id.date_from, tuple(companies.ids)))
        result11 = cr1.dictfetchone()

        opening_balance = abs(result11['opening_bal'])
    
        if result11['opening_bal'] and result11['opening_bal'] > 0.0:
            opeinig_balance_str = ' Dr'
        elif  result11['opening_bal'] and result11['opening_bal'] < 0.0:
            opeinig_balance_str = ' Cr'
        else:
            opeinig_balance_str = False
        return opening_balance, opeinig_balance_str


    def _compute_closing_balance(self, fy_id,rec, companies):
        closing_balance = 0.0
        closing_balance_str = ''
        
        cr1 = self.env.cr
        cr1.execute("""select sum(l.balance) as closing_bal
                        from account_move_line l
                        join account_move m on l.move_id = m.id
                        join account_account a on l.account_id = a.id
                        where a.account_type in ('asset_receivable','liability_payable')
                            and m.state = 'posted' 
                            and l.partner_id = %s 
                            and l.date <= %s
                            AND l.company_id IN %s
                    """,(rec.id, fy_id.date_to, tuple(companies.ids)))
        result11 = cr1.dictfetchone()

        if result11['closing_bal']:
            closing_balance = abs(result11['closing_bal'])
            if result11['closing_bal'] > 0.0:
                closing_balance_str = ' Dr'
            elif  result11['closing_bal'] < 0.0:
                closing_balance_str = ' Cr'
            else:
                closing_balance_str = False
        else:
            closing_balance = 0.0
            closing_balance_str = False
            
        return closing_balance, closing_balance_str


    
    def get_partner_accounting_moves(self, fy_id, rec, companies):
        res = {}
        cust_amt_untaxed_signed = cust_amt_tax_signed = cust_amt_total_signed = cust_taxable_amount = 0.00
        supp_amt_untaxed_signed = supp_amt_tax_signed = supp_amt_total_signed = supp_taxable_amount = 0.00
        
        #For Sales and Purchase Refund 
        cust_amt_untaxed_signed_return = cust_amt_tax_signed_return = cust_amt_total_signed_return = cust_taxable_amount_return = 0.00
        supp_amt_untaxed_signed_return = supp_amt_tax_signed_return = supp_amt_total_signed_return = supp_taxable_amount_return = 0.00
        
        customer_obj = self.env['account.move'].sudo().search(
            [('partner_id', '=', rec.id), ('move_type', '=', 'out_invoice'),
                ('state', '=', 'posted'),
                ('company_id','in', companies.ids),
                ('date', '>=', fy_id.date_from), ('date', '<=', fy_id.date_to)
                ])
        supplier_obj = self.env['account.move'].sudo().search(
            [('partner_id', '=', rec.id), ('move_type', '=', 'in_invoice'),
                ('state', '=', 'posted'),
                ('company_id','in', companies.ids),
                ('date', '>=', fy_id.date_from), ('date', '<=', fy_id.date_to)
                ])
        
        #For Sales and Purchase Refund
        customer_obj_return = self.env['account.move'].sudo().search(
            [('partner_id', '=', rec.id), ('move_type', '=', 'out_refund'),
                ('state', '=', 'posted'),
                ('company_id','in', companies.ids),
                ('date', '>=', fy_id.date_from), ('date', '<=', fy_id.date_to)
                ])
        
        supplier_obj_return = self.env['account.move'].sudo().search(
            [('partner_id', '=', rec.id), ('move_type', '=', 'in_refund'),
                ('state', '=', 'posted'),
                ('company_id','in', companies.ids),
                ('date', '>=', fy_id.date_from), ('date', '<=', fy_id.date_to)
                ])
                
        # ======================= [Sales] =======================
        for i in customer_obj:
            cust_amt_total_signed_i = abs(i.amount_total_signed)
            cust_taxable_amount_i = abs(sum(line.price_subtotal if line.tax_ids else 0.0 for line in i.invoice_line_ids))
            cust_amt_tax_signed_i = abs(i.amount_tax_signed)
            cust_amt_untaxed_signed_i = abs(cust_amt_total_signed_i -  cust_taxable_amount_i - cust_amt_tax_signed_i)
            
            cust_amt_total_signed += (cust_taxable_amount_i + cust_amt_tax_signed_i)
            cust_taxable_amount += cust_taxable_amount_i
            cust_amt_tax_signed += cust_amt_tax_signed_i
            cust_amt_untaxed_signed += cust_amt_untaxed_signed_i
            
        # =================== [Sales Return] ==================== 
        for k in customer_obj_return:
            cust_amt_total_signed_return_k = abs(k.amount_total_signed)
            cust_taxable_amount_return_k = abs(sum(line.price_subtotal if line.tax_ids else 0.0 for line in k.invoice_line_ids))
            cust_amt_tax_signed_return_k = abs(k.amount_tax_signed)
            cust_amt_untaxed_signed_return_k = abs(cust_amt_total_signed_return_k - cust_taxable_amount_return_k - cust_amt_tax_signed_return_k)
            
            
            cust_amt_total_signed_return += (cust_taxable_amount_return_k + cust_amt_tax_signed_return_k)
            cust_taxable_amount_return += cust_taxable_amount_return_k
            cust_amt_tax_signed_return += cust_amt_tax_signed_return_k
            cust_amt_untaxed_signed_return += cust_amt_untaxed_signed_return_k
            
        # ======================= [Combined Sale Report] ==============    
        cust_amt_total_signed -= cust_amt_total_signed_return
        cust_taxable_amount -= cust_taxable_amount_return
        cust_amt_tax_signed -= cust_amt_tax_signed_return
        cust_amt_untaxed_signed -= cust_amt_untaxed_signed_return

        # ======================= [Purchase] =======================
        for j in supplier_obj:
            supp_amt_total_signed_j = abs(j.amount_total_signed)
            supp_taxable_amount_j = abs(sum(line.price_subtotal if line.tax_ids else 0.0 for line in j.invoice_line_ids))
            supp_amt_tax_signed_j = abs(j.amount_tax_signed)
            supp_amt_untaxed_signed_j = abs(supp_amt_total_signed_j - supp_taxable_amount_j - supp_amt_tax_signed_j)
            
            
            supp_amt_total_signed += (supp_taxable_amount_j + supp_amt_tax_signed_j)
            supp_taxable_amount += supp_taxable_amount_j
            supp_amt_tax_signed += supp_amt_tax_signed_j
            supp_amt_untaxed_signed += supp_amt_untaxed_signed_j
            

        # # ======================= [Purchase Return] =======================
        for l in supplier_obj_return:
            supp_amt_total_signed_return_l = abs(l.amount_total_signed)
            supp_taxable_amount_return_l = abs(sum(line.price_subtotal if line.tax_ids else 0.0 for line in l.invoice_line_ids))
            supp_amt_tax_signed_return_l = abs(l.amount_tax_signed)
            supp_amt_untaxed_signed_return_l = abs(supp_amt_total_signed_return_l - supp_taxable_amount_return_l - supp_amt_tax_signed_return_l)
            
            supp_amt_total_signed_return += (supp_taxable_amount_return_l + supp_amt_tax_signed_return_l)
            supp_taxable_amount_return += supp_taxable_amount_return_l
            supp_amt_tax_signed_return += supp_amt_tax_signed_return_l
            supp_amt_untaxed_signed_return += supp_amt_untaxed_signed_return_l
        
        # ====================== [Combined Purchase Report] ======================
        supp_amt_total_signed -= supp_amt_total_signed_return
        supp_taxable_amount -= supp_taxable_amount_return
        supp_amt_tax_signed -= supp_amt_tax_signed_return
        supp_amt_untaxed_signed -= supp_amt_untaxed_signed_return
            
        
        res = {
            'cust_amt_tax_signed':cust_amt_tax_signed,
            'cust_amt_total_signed':cust_amt_total_signed,
            'cust_taxable_amount': cust_taxable_amount,
            'cust_amt_untaxed_signed':cust_amt_untaxed_signed,
            'supp_amt_tax_signed':supp_amt_tax_signed,
            'supp_amt_total_signed':supp_amt_total_signed,
            'supp_taxable_amount':supp_taxable_amount,
            'supp_amt_untaxed_signed':supp_amt_untaxed_signed,
            'cust_amt_tax_signed_return':cust_amt_tax_signed_return,
            'cust_amt_total_signed_return':cust_amt_total_signed_return,
            'cust_taxable_amount_return':cust_taxable_amount_return,
            'cust_amt_untaxed_signed_return':cust_amt_untaxed_signed_return,
            'supp_amt_tax_signed_return':supp_amt_tax_signed_return,
            'supp_amt_total_signed_return':supp_amt_total_signed_return,
            'supp_taxable_amount_return':supp_taxable_amount_return,
            'supp_amt_untaxed_signed_return':supp_amt_untaxed_signed_return
        }
        return res

            

    @api.model
    def _get_report_values(self,docids, data=None):
        model = 'confirm.balance'
        docs = self.env[model].browse(self.env.context.get('active_ids', []))
        wizard_id = self.env[model].browse(self.env.context.get('active_ids', []))
        fy_id = wizard_id.fiscal_year
        partner = wizard_id.partner_id
        companies = self.env['res.company'].sudo().search([])
        opening_balance, opeinig_balance_str = self._compute_opening_balance(fy_id, partner,companies)
        closing_balance, closing_balance_str = self._compute_closing_balance(fy_id,partner, companies)
        line_data = self.get_partner_accounting_moves(fy_id,partner, companies)
        res = {
            'docs': docs,
            'partner':partner,
            'opening_value': opening_balance,
            'opening_value_str': opeinig_balance_str,
            'closing_value': closing_balance,
            'closing_value_str': closing_balance_str,
            'line_data':line_data                                
        }
        return res