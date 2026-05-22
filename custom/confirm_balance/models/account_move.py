from odoo import models, fields, api
from num2words import num2words

class AccountMove(models.Model):
    _inherit = "account.move"

    taxable_amt = fields.Float(string='Taxable Amount', compute='_get_taxable') 


    def _get_taxable(self):
        for order in self:
            order.taxable_amt = sum(order.invoice_line_ids.mapped('taxable_amt'))


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    taxable_amt = fields.Float(string='Taxable Amount', compute='_get_taxable',store=True)

    @api.depends('product_id', 'quantity', 'price_unit','tax_ids')
    def _get_taxable(self):
        for line in self:
            if line.tax_ids:
                line.taxable_amt = line.price_subtotal