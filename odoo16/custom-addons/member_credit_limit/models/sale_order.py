# -*- coding: utf-8 -*-
from odoo import models, fields, _
from odoo.exceptions import AccessDenied


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def action_confirm(self):
        total_amount = self.amount_total
        if self.partner_id:
            if self.partner_id.credit_check and self.partner_id.net_credit_limit <= total_amount:
                raise AccessDenied(_('Customer credit limit exceeded.[Credit Limit = '+str(self.partner_id.net_credit_limit)+']'))
            else:
                reamaining_cr = self.partner_id.net_credit_limit - self.partner_id.due_amount
                if round(reamaining_cr,2) < total_amount and self.partner_id.credit_check:
                    raise AccessDenied(_('Customer credit limit exceeded.'))		
        res = super(SaleOrder, self).action_confirm()
        return res
