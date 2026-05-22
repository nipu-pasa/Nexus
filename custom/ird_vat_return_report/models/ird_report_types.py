# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class IrdReportTypes(models.Model):
    _name = "ird.report.types"
    _description = "IRD Report Types"
    
    
    name = fields.Char(string="Name")
    default_code = fields.Selection([
            ('sale', 'Sales'),
            ('sale_return', 'Sales Return'),
            ('purchase', 'Purchase'),
            ('purchase_return', 'Purchase Return'),
            ('count_tran', 'Count Transaction'),
            ('lacs_tran', '1 Lakh Transaction'),
            ('vat_return', 'VAT Return')
        ], string='Type', default=False, required=True)
    
    string_type = fields.Char(string="String")