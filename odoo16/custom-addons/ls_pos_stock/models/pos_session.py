# -*- coding: utf-8 -*-

from odoo import models


class PosSession(models.Model):
    _inherit = 'pos.session'

    def _pos_data_process(self, loaded_data):
        super()._pos_data_process(loaded_data)
        if self.config_id.stock_location_id and self.config_id.show_stock_location == 'specific':
            location_id = self.env['stock.location'].search_read(
                [('id', '=', self.config_id.stock_location_id.id)])
            loaded_data['stock.location'] = location_id
