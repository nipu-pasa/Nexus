from odoo import fields, models,api

class MemberNumberConfiguration(models.Model):
    _name = 'member.number.configuration'

    start_number = fields.Integer(string="Start Number")
    next_number = fields.Integer(string="Next Number")

    @api.onchange('start_number')
    def _onchange_start_number(self):
        self.next_number = self.start_number


    