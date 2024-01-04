from odoo import fields, models,api

class ResCountry(models.Model):
    _inherit = 'res.country'

    nationality = fields.Many2one('country.nationality', string="Nationality")