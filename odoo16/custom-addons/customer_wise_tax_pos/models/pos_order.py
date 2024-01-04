from odoo import api, fields, models, tools, _

class PosOrder(models.Model):
    _inherit = "pos.order"

    is_fixed_tax_amount = fields.Boolean(string="Is Fixed Customer Tax", default=False)