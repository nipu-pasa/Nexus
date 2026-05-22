# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError

class StockSummaryReport(models.TransientModel):
    _name = "wizard.stock.summary"
    _description = "Stock Summary Report"
    

    start_date = fields.Date('From', required=True)
    end_date = fields.Date('To', required=True, default=fields.Date.today())
    company_id = fields.Many2one('res.company', string='Company', default=lambda self:self.env.company.id)
    location_ids = fields.Many2many('stock.location', string='Locations/Branches', domain="[('company_id.id','=',company_id),('usage','=','internal')]")
    product_category = fields.Many2many('product.category', string='Product Category', default=False)
    show_zero_stock = fields.Boolean(string= 'Show 0 Stock Moves', help="Show Zero Moves Lines In Report")
    first_group_by = fields.Selection([('categ','Category')], string='1st Label Group By', default=False)
    is_report_title = fields.Boolean(string="Report Title", default=True, help="Print Report Title")

    @api.model
    def default_get(self, default_fields):
        res = super(StockSummaryReport, self).default_get(default_fields)
        today = fields.Date.today()
        domain = [('date_from','<=', today),
                  ('date_to','>=', today),
                  ('company_id','=', self.env.company.id)
                ]
        fy = self.env['account.fiscal.year'].sudo().search(domain, limit=1)
        module = self.env['ir.module.module'].sudo().search([('name', '=', 'mrp'),('state','=','installed')], limit=1)

        res.update({
            'start_date' : fy.date_from,
            'end_date' : fy.date_to,
            'fiscal_year' : fy.id,
            'available_mrp':module
        })
        return res
    
    fiscal_year = fields.Many2one('account.fiscal.year', string='Fiscal Year')
    available_mrp = fields.Boolean(string= 'Available MRP')


    @api.onchange('company_id')
    def _onchange_company_id(self):
        self.location_ids = False

    @api.onchange('fiscal_year')
    def _on_change_fiscal_year(self):
        if self.fiscal_year:
            self.start_date = self.fiscal_year.date_from
            self.end_date = self.fiscal_year.date_to

 
    def print_stock_report(self):
        if self.end_date < self.start_date:
            raise UserError(_("Invalid Date Range."))
        datas = {
            'wizard_id': self.id
        }
        return self.env.ref('stock_summary_report.stock_summary_xlsx').report_action(self, data=datas)
