from odoo import fields, models
from odoo.tools import SQL

class SaleOrder(models.Model):
    _inherit = "account.move"

    dealer_name = fields.Many2one( 'dealer.management', string="Dealer",
                                   related="partner_id.dealer_name", store=True)
    
class AccountInvoiceReport(models.Model):
    _inherit = "account.invoice.report"

    dealer_name = fields.Many2one('dealer.management', string='Dealer', readonly=True)

    def _select(self):
        return SQL("%s, partner.dealer_name AS dealer_name", super()._select())

    def _group_by(self):
        return SQL("%s, partner.dealer_name", super()._group_by())