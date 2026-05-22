# -- coding: utf-8 --
from odoo import fields, models


class HrContract(models.Model):
    _inherit = 'hr.contract'
    
    overtime_rate_normal = fields.Monetary('Overtime Rate (Normal)', help='Hourly wage for overtime on normal days.')
    overtime_rate_weekend = fields.Monetary('Overtime Rate (Weekend)', help='Hourly wage for overtime on weekend days.')
