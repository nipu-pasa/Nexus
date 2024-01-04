# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _


class SaleOrderTemplate(models.Model):
    _inherit = 'sale.order.template'

    currency_id = fields.Many2one(related="company_id.currency_id", readonly=True)
    credit_limit = fields.Monetary(string='Credit Limit',currency_field="currency_id")
    deposit_fee = fields.Monetary(string='Deposit Fee',currency_field="currency_id")
    membership_type_id = fields.Many2one('membership.type', string="Membership Type")