from odoo import models,fields,api
import logging
_logger = logging.getLogger(__name__)



class StockMove(models.Model):
    _inherit="stock.move"


    division_id = fields.Many2one("res.division",string="Division",related="picking_id.division_id",store=True)

    product_id = fields.Many2one(
        'product.product', 'Product',
        check_company=True,
        domain="[('id', 'in', allowed_product_ids_with_division_domain)]", index=True, required=True)

    allowed_product_ids_with_division_domain = fields.Many2many(
        'product.product', 
        string="Allowed Products", 
        compute='_compute_allowed_product_ids_with_division_domain'
    )

    @api.depends('picking_id')
    def _compute_allowed_product_ids_with_division_domain(self):
        for move in self:
            picking_division_id = move.picking_id.division_id      
            domain = ['|', ('company_id', '=', False), 
                    ('company_id', 'parent_of', move.company_id.id), 
                    ('type', '!=', 'combo')]
            
            if picking_division_id:
                domain.append(('division_id', '=', picking_division_id.id))
                
            move.allowed_product_ids_with_division_domain = self.env['product.product'].search(domain)



    

