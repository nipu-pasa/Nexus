from odoo import fields,models, api, _
import logging
from odoo.exceptions import UserError
_logger = logging.getLogger(__name__)



class ConfirmBalance(models.TransientModel):
    _name = "confirm.balance"
    _description = "Confirm Balance Wizard"


    @api.model
    def default_get(self, default_fields):
        res = super(ConfirmBalance, self).default_get(default_fields)
        today = fields.Date.today()
        domain = [('date_from','<=', today),
                ('date_to','>=', today),
                # ('company_id','>=', self.env.company.id)
                ]
        fy = self.env['account.fiscal.year'].search(domain, limit=1)

        res.update({
            'fiscal_year' : fy.id,
        })
        return res

    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)
    fiscal_year = fields.Many2one('account.fiscal.year', string='Fiscal Year', required=True, domain="[('company_id','=',company_id)]")
    currency_id = fields.Many2one('res.currency',string='Currency',default=lambda self: self.env.company.currency_id.id)
    partner_id = fields.Many2one('res.partner', string="Customer")
    
    def check_report(self):
        if not self.fiscal_year.date_to or not self.fiscal_year.date_from:
            raise UserError(_("Invalid Fiscal Year [Start/End Date missing]"))
        
        
        data = {}
        data['form'] = self.read()[0]
        return self.env.ref('confirm_balance.confirm_balance_report').report_action(self,data=data)
    

