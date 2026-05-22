# Part of BrowseInfo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError

MAP_INVOICE_TYPE_PARTNER_TYPE = {
    'out_invoice': 'customer',
    'out_refund': 'customer',
    'in_invoice': 'supplier',
    'in_refund': 'supplier',
}

class AccountPayment(models.Model):
    _inherit = 'account.payment'

    @api.model
    def default_get(self, fields):
        rec = super(AccountPayment, self).default_get(fields)
        invoice_defaults = self.reconciled_invoice_ids
        if invoice_defaults and len(invoice_defaults) == 1:
            invoice = invoice_defaults[0]
            rec['division_id'] = invoice.division_id.id
        return rec

    division_id = fields.Many2one('res.division', string="Division", required=True,domain="[('id', 'in', allowed_division_ids)]")
    allowed_division_ids = fields.Binary(
        string="Allowed Divisions", 
        compute='_compute_allowed_division_ids',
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

    @api.onchange('division_id')
    def _onchange_division_id(self):
        selected_division = self.division_id
        if selected_division:
            user_id = self.env['res.users'].browse(self.env.uid)
            user_division = user_id.sudo().division_id
            if user_division and user_division.id != selected_division.id:
                raise UserError("Please select active division only. Other may create the Multi division issue. \n\ne.g: If you wish to add other division then Switch division from the header and set that.") 
