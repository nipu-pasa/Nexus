from odoo import fields, models
from datetime import timedelta

class AccountAnalyticLine(models.Model):
    _inherit = 'account.analytic.line'

    ot_type = fields.Selection(
        [
            ('normal', 'Normal'),
            ('weekend', 'Weekend'),
        ],
        string='Type'
   
    )
