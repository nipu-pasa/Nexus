# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class ResPartner(models.Model):
    _inherit = 'res.partner'

    tax_id = fields.Many2one('account.tax', string="TCD/TDY Charges", domain=[('type_tax_use', '=', 'sale'),('tax_for','=','pos')])
    tax_amount = fields.Float(string="Customer Tax Amount", related='tax_id.amount')
    amount_type = fields.Selection([
        ('fixed', 'Fixed'),
        ('percent', 'Percentage of Price'),
        ], string='Tax Computation',related='tax_id.amount_type')
    
    # is_pos_customer_tax = fields.Boolean(string="Is Customer Tax", compute='_get_is_pos_customer_tax')

    # @api.depends('name')
    # def _get_is_pos_customer_tax(self):
    #     for rec in self:
    #         rec.is_pos_customer_tax = True if self.env.user.branch_id.is_pos_customer_tax else False