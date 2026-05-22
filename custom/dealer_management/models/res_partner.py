from odoo import fields, models

class ResPartner(models.Model):
    _inherit = "res.partner"

    dealer_name = fields.Many2one('dealer.management', string='Dealer')