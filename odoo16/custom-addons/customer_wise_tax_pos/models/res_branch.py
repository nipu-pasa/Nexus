# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class ResBranch(models.Model):
    _inherit = 'res.branch'

    is_pos_customer_tax = fields.Boolean(string="TCD/TDY Charges", default=False)