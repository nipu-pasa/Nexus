# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.
from odoo import api, fields, models, _


class SaleOrderLine(models.Model):
    _inherit = 'sale.order.template.line'

    price_unit = fields.Float(
        string="Unit Price",
        digits='Product Price',
        store=True, readonly=False, required=True)
