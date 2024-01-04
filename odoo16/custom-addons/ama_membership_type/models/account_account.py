from odoo import fields, models, _
from odoo.exceptions import ValidationError


class AccountAccount(models.Model):
    _inherit = 'account.account'
    
    
    membership_type_id = fields.Many2one('membership.type', string="Membership Type")
    
    
class MembershipType(models.Model):
    _name = 'membership.type'
    
    name = fields.Char('Name', required=True)
    tax_id = fields.Many2one('account.tax', string="Customer Tax", domain=[('type_tax_use', '=', 'sale'),('tax_for','=','pos')])
    member_count = fields.Selection([('one','One'), ('two','Two'),('more','More Than Two')], 
                                string="Member Count", default=False)