from odoo import fields, models, _, api


class SaleOrderStage(models.Model):
    _inherit = "sale.order.stage"

    category = fields.Selection([
                        ('draft', 'Quotation'), 
                        ('progress', 'In Progress'), 
                        ('paused', 'Invoicing Pause'), 
                        ('closed', 'Closed'),
                        ('reject', 'Rejected')
                        ],required=True, default='draft')

