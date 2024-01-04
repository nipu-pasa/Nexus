from odoo import models,fields,api
from num2words import num2words

class AccountMove(models.Model):


    _inherit = 'account.move'


    def journal_voucher_print(self):
            return self.env.ref('journal_voucher_print.action_journal_voucher').report_action(self)
    


    @api.model
    def get_amount_in_words_devnagiri(self,total_debit):
        amount_in_words = num2words(total_debit, lang="en_IN").title()
        return amount_in_words