from odoo import models, fields, api

class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    product_stock = fields.Float(
        string='Stock',
        compute='_compute_product_stock',
        store=False,
    )


    @api.depends('product_id', 'order_id.company_id')
    def _compute_product_stock(self):
        for line in self:
            if line.product_id and line.product_id.type in ['product', 'consu']:
                locations = self.env['stock.location'].sudo().search([
                    ('usage', '=', 'internal'),
                    ('show_in_purchase', '=', True),
                    ('company_id', '=', line.order_id.company_id.id),
                ])
                qty = sum(
                    self.env['stock.quant'].sudo().search([
                        ('product_id', '=', line.product_id.id),
                        ('location_id', 'in', locations.ids),
                    ]).mapped('quantity')
                )
                line.product_stock = qty
            else:
                line.product_stock = 0.0
