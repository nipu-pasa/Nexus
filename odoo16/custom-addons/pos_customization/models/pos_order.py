from odoo import api, fields, models, tools, _
from odoo.tools import float_is_zero, float_round, float_repr, float_compare

class PosOrder(models.Model):
    _inherit = "pos.order"

     
    def _prepare_invoice_line(self, order_line):
        res = super(PosOrder, self)._prepare_invoice_line(order_line)
        res.update({
            'customer_note':order_line.customer_note
        })
        return res

