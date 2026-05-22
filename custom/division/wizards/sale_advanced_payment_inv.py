# Part of BrowseInfo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError


class SaleAdvancePaymentInv(models.TransientModel):
    _inherit = 'sale.advance.payment.inv'


    def _create_invoice(self, order, so_line, amount):
        result = super(SaleAdvancePaymentInv, self)._create_invoice(order, so_line, amount)

        division_id = False

        if order.division_id:
            division_id = order.division_id.id
        elif self.env.user.division_id:
            division_id = self.env.user.division_id.id

        result.write({
            'division_id' : division_id
            })

        return result

class AccountPaymentRegisterInv(models.TransientModel):
    _inherit = 'account.payment.register'

    @api.model
    def default_get(self, fields):
        rec = super(AccountPaymentRegisterInv, self).default_get(fields)
        invoice_defaults = self.env['account.move'].browse(self._context.get('active_ids', []))
        if invoice_defaults and len(invoice_defaults) == 1:
            rec['division_id'] = invoice_defaults.division_id.id
        return rec

    division_id = fields.Many2one('res.division')

    @api.onchange('division_id')
    def _onchange_division_id(self):
        selected_brach = self.division_id
        if selected_brach:
            user_id = self.env['res.users'].browse(self.env.uid)
            user_division = user_id.sudo().division_id
            if user_division and user_division.id != selected_brach.id:
                raise UserError("Please select active division only. Other may create the Multi division issue. \n\ne.g: If you wish to add other division then Switch division from the header and set that.") 