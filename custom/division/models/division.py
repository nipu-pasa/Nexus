from odoo import api, fields, models, _

class ResDivision(models.Model):
    _name = 'res.division'
    _description = 'Division'

    name = fields.Char(required=True)