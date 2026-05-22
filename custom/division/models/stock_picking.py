# Part of BrowseInfo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError
import logging
_logger = logging.getLogger(__name__)


class StockPicking(models.Model):
    _inherit = 'stock.picking'


    allowed_division_ids = fields.Binary(
        string="Allowed Divisions", 
        compute='_compute_allowed_division_ids'
        )

    @api.depends('company_id')
    @api.depends_context('company','uid')
    def _compute_allowed_division_ids(self):
        user_allowed_divisions = self.env.user.division_ids
        
        for template in self:        
            if user_allowed_divisions: 
                template.allowed_division_ids = user_allowed_divisions.ids
            else:
                divisions = self.env['res.division'].search([])
                template.allowed_division_ids = divisions.ids

    @api.model
    def default_get(self, default_fields):
        res = super(StockPicking, self).default_get(default_fields)
        if self.env.user.division_id:
            res.update({
                'division_id' : self.env.user.division_id.id or False
            })
        return res

    division_id = fields.Many2one('res.division', string="Division",domain="[('id', 'in', allowed_division_ids)]")
    
    @api.onchange("move_ids_without_package")
    def _onchange_stockmove(self):
        for rec in self:
            res = {}
            if rec.division_id:
                product_ids = self.env['product.product'].search([
                    ('division_id', '=', rec.division_id.id),
                ]).ids
                
                res["domain"] = {"product_id": [("id", "in", product_ids)]}
            else:
                res["domain"] = {"product_id": []}
            return res
    
    
    
    
    
    
    
    
    
    
    
    
    
    # @api.onchange('division_id')
    # def _onchange_division_id(self):
    #     selected_brach = self.division_id
    #     if selected_brach:
    #         user_id = self.env['res.users'].browse(self.env.uid)
    #         user_division = user_id.sudo().division_id
    #         if user_division and user_division.id != selected_brach.id:
    #             raise UserError("Please select active division only. Other may create the Multi division issue. \n\ne.g: If you wish to add other division then Switch division from the header and set that.")