from odoo import fields, models

class SaleOrder(models.Model):
    _inherit = "sale.order"

    dealer_name = fields.Many2one(
        'dealer.management',
        string="Dealer",
        related="partner_id.dealer_name",
        store=True)
