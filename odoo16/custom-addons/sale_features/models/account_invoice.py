from odoo import api, models, fields, _ 

class AccountInvoice(models.Model):
    _inherit = "account.move"

    customer_address = fields.Char(string="Address", readonly=True, compute="_compute_address")
    remarks = fields.Text(string="Remarks")
    total_case = fields.Text(string="Total Case")
    
    @api.onchange('partner_id')
    def _compute_address(self):
        for rec in self:
            rec.customer_address = rec.partner_id.street