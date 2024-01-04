# -*- coding: utf-8 -*-

from odoo import models


class PosConfig(models.Model):
    _inherit = 'pos.config'

    def get_display_stock_pos(self):

        return self.env['ir.config_parameter'].sudo().get_param(
            'ls_pos_stock.hide_out_of_stock_product')
