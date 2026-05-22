from odoo import api, fields, models, _
import logging
_logger = logging.getLogger(__name__)


class ProductTemplateIn(models.Model):
    _inherit = 'product.template'


    allowed_division_ids = fields.Binary(
        string="Allowed Divisions", 
        compute='_compute_cost_currency_id'
        )

    @api.depends('company_id')
    @api.depends_context('company')
    def _compute_cost_currency_id(self):
        """
         Update Defaut Compute Function To Add User Alloweed Divisions IDS Domain

        """
    
        env_currency_id = self.env.company.currency_id.id
        user_allowed_divisions = self.env.user.division_ids
        for template in self:
            template.cost_currency_id = template.company_id.sudo().currency_id.id or env_currency_id
            
            if user_allowed_divisions: 
                # Store as list of IDs instead of recordset
                template.allowed_division_ids = user_allowed_divisions.ids
            else:
                divisions = self.env['res.division'].search([])
                template.allowed_division_ids = divisions.ids

    division_id = fields.Many2one(
        'res.division', 
        string="Division",
        required=True,
        domain="[('id', 'in', allowed_division_ids)]"
    )
    



class ProductVariantIn(models.Model):
    _inherit = 'product.product'

    division_id = fields.Many2one('res.division',related="product_tmpl_id.division_id",string="Division")