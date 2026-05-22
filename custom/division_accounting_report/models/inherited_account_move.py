
from odoo import models, api, fields, _
from odoo.tools.misc import format_date


class AccountMove(models.Model):
    _inherit = 'account.move'

    division_name = fields.Char(string='Division Name', related='division_id.name', store=True, index=True)

class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    division_name = fields.Char(string='Division Name', related='division_id.name', store=True, index=True)