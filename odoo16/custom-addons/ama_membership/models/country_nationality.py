from odoo import fields, models,api

class CountryNationality(models.Model):
    _name = 'country.nationality'

    name = fields.Char(string="Nationality")
    country_id = fields.Many2one('res.country',string="Country Name")
    code = fields.Char(string="Country Code", related='country_id.code')
    