from odoo import fields, models


class PosConfig(models.Model):
    _inherit = "pos.config"

    is_customer_tax = fields.Boolean(string='Is Customer Tax')