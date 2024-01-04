from odoo import fields, models,api

class CountryCallingCode(models.Model):
    _name = 'country.calling.code'

    name = fields.Char(string="Display Name", compute="_get_name",store=True)
    country = fields.Many2one('res.country',string="Country Name")
    code = fields.Char(string="Country Code", related="country.code")
    phone_code = fields.Integer(string="Country Calling Code", related="country.phone_code")

    @api.depends('country','code','phone_code')
    def _get_name(self):
        for rec in self:
            if rec.country:
                rec.name = rec.code+'(+'+str(rec.phone_code)+')'
    