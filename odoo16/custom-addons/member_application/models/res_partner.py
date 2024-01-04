from odoo import fields, models, _, api

class ResPartner(models.Model):
    _inherit = 'res.partner'

    member_application = fields.Many2one('member.application', string="Member Application")