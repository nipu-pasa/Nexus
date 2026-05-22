from odoo import models,fields


class StockValuationLayer(models.Model):
    _inherit="stock.valuation.layer"


    division_id = fields.Many2one("res.division",string="Division",related="move_id.division_id",store=True)