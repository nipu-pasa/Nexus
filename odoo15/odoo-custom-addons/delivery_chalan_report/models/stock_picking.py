from odoo import models,fields



class StockPicking(models.Model):
    _inherit='stock.picking'




    def delivery_chalan_print(self):
        return self.env.ref('delivery_chalan_report.action_print_delivery_chalan').report_action(self)
