from odoo import models,fields,api
import logging
_logger = logging.getLogger(__name__)



class StockMoveLine(models.Model):
    _inherit="stock.move.line"


    division_id = fields.Many2one("res.division",string="Division",related="move_id.division_id",store=True)