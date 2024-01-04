
from odoo import models, fields, api
from num2words import num2words


class AccountPayment(models.Model):
    _inherit = 'account.payment'

    check = fields.Char(string='Check')

    amount_in_words = fields.Char(string='Amount in Words', compute='compute_amount_in_words', store=True)

    @api.depends('amount','currency_id')
    def compute_amount_in_words(self):
        for record in self:
            if record.amount:
                amount_in_words = record.currency_id.amount_to_text(record.amount)
                record.amount_in_words = amount_in_words
            else:
                record.amount_in_words = False