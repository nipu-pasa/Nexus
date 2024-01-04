from odoo import api, models, fields, _ 

class SaleOrder(models.Model):
    _inherit = "sale.order"

    customer_address = fields.Char(string="Address", readonly=True, compute="_compute_address")
    remarks = fields.Text(string="Remarks")
    total_case = fields.Text(string="Total Case")

    invoice_cash_rounding_id = fields.Many2one(
        comodel_name='account.cash.rounding',
        string='Cash Rounding Method',
        readonly=True,
        states={'draft': [('readonly', False)]},
        help='Defines the smallest coinage of the currency that can be used to pay by cash.',
        default=lambda self : self.env['account.cash.rounding'].search([])
    )
    
    def _prepare_invoice(self, ):
        invoice_vals = super(SaleOrder, self)._prepare_invoice()
        invoice_vals.update({
            'remarks': self.remarks,
            'total_case': self.total_case,
            'invoice_cash_rounding_id': self.invoice_cash_rounding_id.id,
        })
        return invoice_vals
    
    @api.onchange('partner_id')
    def _compute_address(self):
        self.customer_address = self.partner_id.street