# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class AccountTax(models.Model):
    _inherit = 'account.tax'

    pos_amount_type = fields.Selection([
        ('fixed', 'Fixed'),
        ('percent', 'Percentage of Price'),
        ], string='Tax Computation',default=False)
    
    tax_for = fields.Selection([
        ('pos', 'POS'),
        ('other', 'Other'),
        ], string='Tax For', default=False)

    @api.onchange('pos_amount_type')
    def _operation_onchange(self):
        for rec in self:
            rec.amount_type = rec.pos_amount_type