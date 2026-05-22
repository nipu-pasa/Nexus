from odoo import models, fields, api

class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    product_stock = fields.Float(
        string='Stock',
        compute='_compute_product_stock',
        store=False,
    )

    @api.depends('product_id')
    def _compute_product_stock(self):
        for line in self:
            if line.product_id and line.product_id.type in ['product', 'consu']:
                locations = self.env['stock.location'].search([
                    ('usage', '=', 'internal'),
                    ('show_in_purchase', '=', True)
                ])
                qty = sum(
                    self.env['stock.quant'].search([
                        ('product_id', '=', line.product_id.id),
                        ('location_id', 'in', locations.ids),
                    ]).mapped('quantity')
                )
                line.product_stock = qty
            else:
                line.product_stock = 0.0