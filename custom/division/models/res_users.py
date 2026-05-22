from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ResUsers(models.Model):
    _inherit = 'res.users'

    division_ids = fields.Many2many('res.division', string="Allowed Division")
    division_id = fields.Many2one('res.division', string= 'Division')