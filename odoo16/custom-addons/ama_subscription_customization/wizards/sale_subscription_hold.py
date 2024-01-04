# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from datetime import datetime

class SaleSubscriptionHold(models.TransientModel):
    _name = "sale.subscription.hold"

    hold_until_date = fields.Date(string="Hold Until Date" , default=datetime.today())
    sale_id = fields.Many2one('sale.order',string='Subscription')

    def do_hold(self):
       
        hold_stage_id = self.env['sale.order.stage'].search([('category','=','paused')],limit=1)
        self.sale_id.update({
            'hold_until_date' :self.hold_until_date,
            'stage_id' : hold_stage_id.id
        })