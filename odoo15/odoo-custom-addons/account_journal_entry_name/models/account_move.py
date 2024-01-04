from odoo import models,fields





class AccountMove(models.Model):
    _inherit='account.move'

    payment_name = fields.Char(related='payment_id.name', string='Payment Name')




   

