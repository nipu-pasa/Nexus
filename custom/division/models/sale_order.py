# Part of BrowseInfo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError


class SaleOrder(models.Model):
    _inherit = 'sale.order'
    
    division_id = fields.Many2one('res.division', string="Division")

    
    def _prepare_invoice(self):
        res = super(SaleOrder, self)._prepare_invoice()
        res['division_id'] = self.division_id.id
        return res


    @api.onchange('division_id')
    def _onchange_division_id(self):
        selected_brach = self.division_id
        if selected_brach:
            user_id = self.env['res.users'].browse(self.env.uid)
            user_division = user_id.sudo().division_id
            if user_division and user_division.id != selected_brach.id:
                raise UserError("Please select active division only. Other may create the Multi division issue. \n\ne.g: If you wish to add other division then Switch division from the header and set that.")

