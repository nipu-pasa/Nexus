from odoo import models, fields

class StockLocation(models.Model):
    _inherit = 'stock.location'

    show_in_purchase = fields.Boolean("Show in Purchase", default=False)