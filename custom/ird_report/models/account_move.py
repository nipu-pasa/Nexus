from odoo import fields, models, api

class AccountMove(models.Model):
    _inherit = "account.move"

    amount_discount = fields.Monetary(string='Discount', store=True, readonly=True, compute='_compute_discount_amount',
                                      track_visibility='always')
    
    @api.depends('invoice_line_ids.price_unit','invoice_line_ids.discount','invoice_line_ids.quantity')
    def _compute_discount_amount(self):
        for move in self:
            total_discount = 0.00
            for line in move.invoice_line_ids:
                if line.discount:
                    line_discount = (line.price_unit * line.quantity) * (line.discount / 100)
                    total_discount += line_discount
            move.amount_discount = total_discount