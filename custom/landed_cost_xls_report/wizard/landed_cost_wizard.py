# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError

class LandedCostReportWizard(models.TransientModel):
    _name = "stock.landed.cost.wizard"
    _description = "Landed Cost Excel Report Wizard"


    company_id = fields.Many2one('res.company', string='Company', required=True, default=lambda self:self.env.company.id)
    product_category = fields.Many2one('product.category', string='Product Category', default=False)
    product_ids = fields.Many2many('product.product', string='Products', default=False)
    product_by = fields.Selection([('categ','Product Category'),
                                   ('product','Products'),
                                   ], string='Product Selection', default='categ')
    

    def _get_fiscal_year(self):
        today = fields.Date.today()
        domain = [('date_from','<=', today),
                  ('date_to','>=', today)]
        return self.env['account.fiscal.year'].search(domain, limit=1)
    

    fiscal_year = fields.Many2one('account.fiscal.year', string='Fiscal Year', default=_get_fiscal_year)

    @api.onchange('product_by')
    def _onchange_product_by(self):
        if self.product_by == 'categ':
            self.product_ids = False
        
        if self.product_by == 'product':
            self.product_category = False

        
    def print_report(self):
        datas = {
            'wizard_id': self.id
        }
        return self.env.ref('landed_cost_xls_report.stock_landed_cost_report_xlsx').report_action(self, data=datas)
