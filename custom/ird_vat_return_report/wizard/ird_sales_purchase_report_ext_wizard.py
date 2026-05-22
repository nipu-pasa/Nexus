# -*- coding: utf-8 -*-
import calendar
from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
from datetime import datetime, timedelta, date
import nepali_datetime



class IrdSalesPurchaseReportWizard(models.TransientModel):
    _name = "ird.sales.purchase.report.ext.wizard"
    _description = "IRD Sale/Purchase Register"
    
    
    start_date = fields.Date(string='Start Date', required=True)
    end_date = fields.Date(string="End Date", required=True)
    # start_date = fields.Date(string='Start Date', required=True, default=datetime.today().replace(day=1))
    # end_date = fields.Date(string="End Date", required=True, default=datetime.now().replace(day = calendar.monthrange(datetime.now().year, datetime.now().month)[1]))
    invoice_type = fields.Many2many('ird.report.types', string='Type', required=True, default=lambda self:self.env['ird.report.types'].search([]))
    company_id = fields.Many2one('res.company', string="Company", default=lambda self :self.env.company)
    date_period = fields.Selection([('monthly', 'Monthly'), ('custom', 'Custom Date')], string="Date Period", default='monthly')
    year_bs = fields.Char(string='Year', placeholder="YYYY")
    nepali_months = fields.Selection([
                                      ('1', 'Baisakh'), 
                                      ('2', 'Jestha'),
                                      ('3', 'Ashad'),
                                      ('4', 'Shrawan'),
                                      ('5', 'Bhadra'),
                                      ('6', 'Ashwin'), 
                                      ('7', 'Kartik'),
                                      ('8', 'Mangsir'),
                                      ('9', 'Poush'),
                                      ('10', 'Magh'),
                                      ('11', 'Falgun'),
                                      ('12', 'Chaitra'),
                                    ], string="Month", default=False)
    
    # @api.model
    # def default_get(self, default_fields):
    #     res = super(IrdSalesPurchaseReportWizard, self).default_get(default_fields)
    #     today = fields.Date.today()
    #     domain = [('date_from','<=', today),
    #               ('date_to','>=', today)]
    #     fy = self.env['account.fiscal.year'].search(domain, limit=1)
    #     res.update({
    #         'start_date' : fy.date_from,
    #         'end_date' : fy.date_to,
    #         'fiscal_year' : fy.id,
    #         'year_bs' : nepali_datetime.date.from_datetime_date(fields.Date.from_string(fy.date_from)).year if fy.date_from else ''
    #     })
    #     return res
    
    # fiscal_year = fields.Many2one('account.fiscal.year', string='Fiscal Year')
    
    
    
    @api.onchange('year_bs')
    def _onchange_year_bs(self):
        if self.year_bs and (not self.year_bs.isdigit() or len(self.year_bs) > 4):
            raise ValidationError(_("Invalid Year."))
        elif self.year_bs.isdigit() and not (1975 <= int(self.year_bs) <= 2100):
            raise ValidationError(_("Invalid Year.")) 
        
                    
    @api.onchange('date_period', 'fiscal_year')
    def _onchange_date_period(self):
        self.nepali_months = False
        self.year_bs = ''
        # self.start_date = self.fiscal_year.date_from if self.fiscal_year.date_from and self.date_period == 'fiscal_year' else False
        # self.end_date = self.fiscal_year.date_to if self.fiscal_year.date_to and self.date_period == 'fiscal_year' else False
        self.year_bs = nepali_datetime.date.from_datetime_date(fields.Date.from_string(datetime.today().date())).year

            
    def _update_start_end_dates_by_bs_month(self, year, month):
            date_start = nepali_datetime.date(year, month, 1)
            self.start_date = date_start.to_datetime_date()
            next_month = month + 1
            
            if next_month > 12:
                next_month = 1
                year += 1
            end_date_of_month = nepali_datetime.date(
                year, next_month, 1) - timedelta(days=1)
            self.end_date = end_date_of_month.to_datetime_date()
            
                    
        
    @api.onchange('nepali_months','year_bs')
    def _onchange_nepali_months(self):
        # if not self.fiscal_year:
        #     raise ValidationError(_("Fiscal Year is not found."))
        
        if self.year_bs and self.nepali_months:
            year_bs = int(self.year_bs)
            self._update_start_end_dates_by_bs_month(year_bs, int(self.nepali_months))
    
    
    @api.onchange('start_date', 'end_date')
    def _check_dates(self):
        for rec in self:
            if rec.start_date and rec.end_date and rec.end_date < rec.start_date:
                raise ValidationError(_("Invalid Date Range."))
    

    def print_xls_report(self):
        """ Function that call report action """
        
        if self.end_date < self.start_date:
            raise ValidationError(_("Invalid Date Range."))
        
        datas = {
            'wizard_id': self.id
        }
    
        report_obj = self.env.ref('ird_vat_return_report.report_action_ird_sale_purchase_ext')
        report_obj.sudo().name = f"VAT_Return{self.start_date}_to_{self.end_date}"
        report_action= report_obj.report_action(self, data=datas)
        # report_action['close_on_report_download'] = False
        return report_action