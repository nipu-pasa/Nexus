from odoo import models,fields,api
import logging
_logger = logging.getLogger(__name__)
class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'
    
    
    apply_packaging_from_wizard = fields.Boolean(string="Apply Packaging from wizard",default=False)
    
    @api.onchange('product_id')
    def _onchange_product_id_set_packaging(self):
        if self.product_id and self.apply_packaging_from_wizard == False:
            packaging_recs = self.env['product.packaging'].search([
                ('product_id', '=', self.product_id.id)
            ])
            self.product_packaging_id = packaging_recs[:1].id if packaging_recs else False
            self.product_uom = self.product_id.uom_id.id if self.product_id.uom_id else False

    