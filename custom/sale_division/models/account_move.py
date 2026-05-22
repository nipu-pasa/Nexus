from odoo import models, fields

class AccountMove(models.Model):
    _inherit = 'account.move'

    outgoing_picking_id = fields.Many2one('stock.picking', string='Sales Related Picking', copy=False, help='The stock picking related to this invoice.')
