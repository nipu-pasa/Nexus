import pytz
import datetime
from datetime import datetime, timedelta, date
import nepali_datetime
from odoo import models, fields, _
from odoo.exceptions import UserError
from itertools import groupby
from operator import itemgetter


class ReportIrdsalepurchase(models.AbstractModel):
    _name = 'report.ird_vat_return_report.report_ird.xlsx'
    _inherit = 'report.report_xlsx.abstract'
    _description = 'Vat Return Report'
    
    
    
    def get_invoice_domain(self, wizard_data):
        companies = wizard_data.company_id if wizard_data.company_id else self.env['res.company'].sudo().search([])
        domain =  [('date', '>=', wizard_data.start_date),
                ('date', '<=', wizard_data.end_date),
                ('state', '=', 'posted'), 
                ('move_type', 'in', ('out_invoice','in_invoice','out_refund','in_refund')),
                ('company_id', 'in', companies.ids)]
        return domain
    

    def get_out_invoice_domain(self, wizard_data):
        companies = wizard_data.company_id if wizard_data.company_id else self.env['res.company'].sudo().search([])
        domain =  [('date', '>=', wizard_data.start_date),
                ('date', '<=', wizard_data.end_date),
                ('state', '=', 'posted'), 
                ('move_type', '=', 'out_invoice'),
                ('company_id', 'in', companies.ids)]
        return domain
        

    def get_out_refund_domain(self, wizard_data):
        companies = wizard_data.company_id if wizard_data.company_id else self.env['res.company'].sudo().search([])
        domain =  [('date', '>=', wizard_data.start_date),
                ('date', '<=', wizard_data.end_date), 
                ('state', '=', 'posted'), 
                ('move_type', '=', 'out_refund'),
                ('company_id', 'in', companies.ids)]
        return domain
    

    def get_in_invoice_domain(self, wizard_data):
        companies = wizard_data.company_id if wizard_data.company_id else self.env['res.company'].sudo().search([])
        domain =  [('date', '>=', wizard_data.start_date),
                ('date', '<=', wizard_data.end_date),
                ('state', '=', 'posted'), 
                ('move_type', '=', 'in_invoice'),
                ('skip_in_ird_report', '=', False),
                ('company_id', 'in', companies.ids)]
        return domain
    

    def get_in_refund_domain(self, wizard_data):
        companies = wizard_data.company_id if wizard_data.company_id else self.env['res.company'].sudo().search([])
        domain =  [('date', '>=', wizard_data.start_date),
                ('date', '<=', wizard_data.end_date), 
                ('state', '=', 'posted'), 
                ('move_type', '=', 'in_refund'),
                ('skip_in_ird_report', '=', False),
                ('company_id', 'in', companies.ids)]
        return domain
    
        
    def print_sale_register(self, wizard_data, workbook, type, sheet):
        data_line_no_bg = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'left',  'border': True})
        format_monetary = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'num_format': '#,##0.00', 'bold': False, 'border': True})
        format_number = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'right', 'bold': False, 'border': True})
        data_line_no_bg_center = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'center',  'bold': True, 'border': True})
        format_monetary_bold = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'num_format': '#,##0.00', 'bold': True, 'border': True})
        
        
        invoices = self.env['account.move'].sudo().search(self.get_out_invoice_domain(wizard_data),order='invoice_date, name')
        # invoices = invoices.sorted(key=lambda r: r.invoice_date)
        if invoices:
            row = 7
            grand_amount_untaxed = grand_non_taxable_amount = grand_taxable_amount = grand_tax_amount = grand_export_amount = 0.0
            
            
            for rec in invoices:
                taxable_amount = total = 0.0
                
                amount_untaxed = rec.amount_untaxed
                # total = rec.amount_total if not rec.pp_no else 0.0
                taxable_amount = sum([line.price_subtotal for line in rec.invoice_line_ids if line.tax_ids and not rec.pp_no])
                non_taxable_amount = sum([line.price_subtotal for line in rec.invoice_line_ids if not line.tax_ids and not rec.pp_no])
                tax_amount = rec.amount_tax if not rec.pp_no else 0.0
                export_amount = amount_untaxed if rec.pp_no else 0.0
                export_country = rec.partner_id.country_id.name if rec.partner_id.country_id and rec.partner_id.country_id.name != 'Nepal' else ''
                
                                
                sheet.write(row, 0, str(self.date_converter(rec.invoice_date).strftime('%Y.%m.%d')), data_line_no_bg)
                sheet.write(row, 1, str(rec.name), data_line_no_bg)
                sheet.write(row, 2, str(rec.partner_id.name), data_line_no_bg)
                sheet.write(row, 3, str(rec.partner_id.vat) if rec.partner_id.vat else '', format_number)
                sheet.write(row, 4, amount_untaxed, format_monetary)
                sheet.write(row, 5, non_taxable_amount, format_monetary)
                sheet.write(row, 6, taxable_amount, format_monetary)
                sheet.write(row, 7, tax_amount, format_monetary)
                sheet.write(row, 8, export_amount, format_monetary)
                sheet.write(row, 9, '   '+export_country, data_line_no_bg)
                sheet.write(row, 10, rec.pp_no if rec.pp_no else '', data_line_no_bg)
                sheet.write(row, 11, str(rec.pp_date.strftime('%Y.%m.%d')) if rec.pp_date else '', data_line_no_bg)
                
                grand_amount_untaxed += amount_untaxed
                grand_non_taxable_amount += non_taxable_amount
                grand_taxable_amount += taxable_amount
                grand_tax_amount += tax_amount
                grand_export_amount += export_amount
                
                row = row + 1
            sheet.merge_range(row,0,row,3, 'कूल जम्मा', data_line_no_bg_center)
            sheet.write(row, 4, grand_amount_untaxed, format_monetary_bold)
            sheet.write(row, 5, grand_non_taxable_amount, format_monetary_bold)
            sheet.write(row, 6, grand_taxable_amount, format_monetary_bold)
            sheet.write(row, 7, grand_tax_amount, format_monetary_bold)
            sheet.write(row, 8, grand_export_amount, format_monetary_bold)
            sheet.write(row, 9, '', format_monetary_bold)
            sheet.write(row, 10, '', format_monetary_bold)
            sheet.write(row, 11, '', format_monetary_bold)
        
        
    def print_sale_return_register(self, wizard_data, workbook, type, sheet):
        data_line_no_bg = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'left',  'border': True})
        format_monetary = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'num_format': '#,##0.00', 'bold': False, 'border': True})
        format_number = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'right', 'bold': False, 'border': True})
        data_line_no_bg_center = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'center',  'bold': True, 'border': True})
        format_monetary_bold = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'num_format': '#,##0.00', 'bold': True, 'border': True})
        
        invoices = self.env['account.move'].sudo().search(self.get_out_refund_domain(wizard_data), order='invoice_date, name')
        # invoices = invoices.sorted(key=lambda r: r.invoice_date)
        if invoices:
            row = 7
            grand_amount_untaxed = grand_non_taxable_amount = grand_taxable_amount = grand_tax_amount = 0.0
            
            
            for rec in invoices:
                taxable_amount = total = 0.0
                
                amount_untaxed = rec.amount_untaxed
                # total = rec.amount_total if not rec.pp_no else 0.0
                taxable_amount = sum([line.price_subtotal for line in rec.invoice_line_ids if line.tax_ids and not rec.pp_no])
                non_taxable_amount = sum([line.price_subtotal for line in rec.invoice_line_ids if not line.tax_ids and not rec.pp_no])
                tax_amount = rec.amount_tax if not rec.pp_no else 0.0
                                
                sheet.write(row, 0, str(self.date_converter(rec.invoice_date).strftime('%Y.%m.%d')), data_line_no_bg)
                sheet.write(row, 1, str(rec.name), data_line_no_bg)
                sheet.write(row, 2, str(rec.partner_id.name), data_line_no_bg)
                sheet.write(row, 3, str(rec.partner_id.vat) if rec.partner_id.vat else '', format_number)
                sheet.write(row, 4, amount_untaxed, format_monetary)
                sheet.write(row, 5, non_taxable_amount, format_monetary)
                sheet.write(row, 6, taxable_amount, format_monetary)
                sheet.write(row, 7, tax_amount, format_monetary)
                
                grand_amount_untaxed += amount_untaxed
                grand_non_taxable_amount += non_taxable_amount
                grand_taxable_amount += taxable_amount
                grand_tax_amount += tax_amount
            
                row = row + 1  
            
            sheet.merge_range(row,0,row,3, 'कूल जम्मा', data_line_no_bg_center)
            sheet.write(row, 4, grand_amount_untaxed, format_monetary_bold)
            sheet.write(row, 5, grand_non_taxable_amount, format_monetary_bold)
            sheet.write(row, 6, grand_taxable_amount, format_monetary_bold)
            sheet.write(row, 7, grand_tax_amount, format_monetary_bold)

           
    def print_purchase_register(self, wizard_data, workbook, type, sheet):
        data_line_no_bg = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'left',  'border': True})
        data_line_no_bg_center = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'center',  'bold': True, 'border': True})
        format_monetary = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'num_format': '#,##0.00', 'bold': False, 'border': True})
        format_monetary_bold = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'num_format': '#,##0.00', 'bold': True, 'border': True})
        
        format_number = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'right', 'bold': False, 'border': True})
        
        invoices = self.env['account.move'].sudo().search(self.get_in_invoice_domain(wizard_data), order='invoice_date, name')
        # invoices = invoices.sorted(key=lambda r: r.invoice_date)
        if invoices:
            row = 7
            grand_amount_untaxed = grand_non_taxable_purchase_import = grand_taxable_purchase = grand_tax_amount = 0.0
            grand_taxable_purchase_import = grand_tax_amount_import = grand_capital_purchase_import = grand_capital_purchase_import_vat = 0.0
            
            for rec in invoices:
                tax_amount_import = 0.0
                
                amount_untaxed = rec.amount_untaxed
                non_taxable_purchase_import = sum([line.price_subtotal if not line.tax_ids and not rec.import_vat else 0.0 for line in rec.invoice_line_ids])
                taxable_purchase = sum([line.price_subtotal if line.account_id.account_type != 'asset_non_current' 
                        and line.tax_ids and not rec.pp_no else 0.0 for line in rec.invoice_line_ids])
                tax_amount = sum([line.tax_amount if line.account_id.account_type != 'asset_non_current' 
                        and line.tax_ids and not rec.pp_no else 0.0 for line in rec.invoice_line_ids])
                tax_amount_import = rec.import_vat or tax_amount_import
                taxable_purchase_import = tax_amount_import / 0.13 if tax_amount_import else 0.0
                
                
                asset_lines_total = sum([line.price_subtotal if line.account_id.account_type == 'asset_non_current'
                        and rec.import_vat else 0.0 for line in rec.invoice_line_ids])
                capital_purchase_import_vat = (rec.import_vat / amount_untaxed)*asset_lines_total if rec.import_vat else sum([line.tax_amount if line.account_id.account_type == 'asset_non_current' 
                        and line.tax_ids else 0.0 for line in rec.invoice_line_ids])
                capital_purchase_import = capital_purchase_import_vat / 0.13 if capital_purchase_import_vat else 0.0
                
                tax_amount_import = rec.import_vat - capital_purchase_import_vat or tax_amount_import if rec.import_vat else 0.0
                taxable_purchase_import = tax_amount_import / 0.13 if tax_amount_import else 0.0
                
                amount_total = non_taxable_purchase_import + taxable_purchase + taxable_purchase_import + capital_purchase_import
                
                
                
                
                sheet.write(row, 0, str(self.date_converter(rec.invoice_date).strftime('%Y.%m.%d')), data_line_no_bg)
                sheet.write(row, 1, str(rec.ref) if rec.ref else '', data_line_no_bg)
                sheet.write(row, 2, rec.pp_no if rec.pp_no else '', data_line_no_bg)
                sheet.write(row, 3, str(rec.partner_id.name), data_line_no_bg)
                sheet.write(row, 4, str(rec.partner_id.vat) if rec.partner_id.vat else '', format_number)
                sheet.write(row, 5, amount_total, format_monetary)
                sheet.write(row, 6, non_taxable_purchase_import, format_monetary)
                sheet.write(row, 7, taxable_purchase, format_monetary)
                sheet.write(row, 8, tax_amount, format_monetary)
                sheet.write(row, 9, taxable_purchase_import, format_monetary)
                sheet.write(row, 10, tax_amount_import, format_monetary)
                sheet.write(row, 11, capital_purchase_import, format_monetary)
                sheet.write(row, 12, capital_purchase_import_vat, format_monetary)
                
                grand_amount_untaxed += amount_untaxed
                grand_non_taxable_purchase_import += non_taxable_purchase_import
                grand_taxable_purchase += taxable_purchase
                grand_tax_amount += tax_amount
                grand_taxable_purchase_import += taxable_purchase_import
                grand_tax_amount_import += tax_amount_import
                grand_capital_purchase_import += capital_purchase_import
                grand_capital_purchase_import_vat += capital_purchase_import_vat
                
                row = row + 1  
            sheet.merge_range(row,0,row,4, 'कूल जम्मा', data_line_no_bg_center)
            sheet.write(row, 5, grand_amount_untaxed, format_monetary_bold)
            sheet.write(row, 6, grand_non_taxable_purchase_import, format_monetary_bold)
            sheet.write(row, 7, grand_taxable_purchase, format_monetary_bold)
            sheet.write(row, 8, grand_tax_amount, format_monetary_bold)
            sheet.write(row, 9, grand_taxable_purchase_import, format_monetary_bold)
            sheet.write(row, 10, grand_tax_amount_import, format_monetary_bold)
            sheet.write(row, 11, grand_capital_purchase_import, format_monetary_bold)
            sheet.write(row, 12, grand_capital_purchase_import_vat, format_monetary_bold)
        
           
    def print_purchase_return_register(self, wizard_data, workbook, type, sheet):
        data_line_no_bg = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'left',  'border': True})
        data_line_no_bg_center = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'center',  'bold': True, 'border': True})
        format_monetary = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'num_format': '#,##0.00', 'bold': False, 'border': True})
        format_monetary_bold = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'num_format': '#,##0.00', 'bold': True, 'border': True})
        format_number = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'right', 'bold': False, 'border': True})
        
        invoices = self.env['account.move'].sudo().search(self.get_in_refund_domain(wizard_data), order='invoice_date, name')
        # invoices = invoices.sorted(key=lambda r: r.invoice_date)
        if invoices:
            row = 7
            grand_amount_untaxed = grand_non_taxable_purchase_import = grand_taxable_purchase = grand_tax_amount = 0.0
            grand_taxable_purchase_import = grand_tax_amount_import = grand_capital_purchase_import = grand_capital_purchase_import_vat = 0.0
            
            
            for rec in invoices:
                tax_amount_import = 0.0
                
                amount_untaxed = rec.amount_untaxed
                non_taxable_purchase_import = sum([line.price_subtotal if not line.tax_ids and not rec.import_vat else 0.0 for line in rec.invoice_line_ids])
                taxable_purchase = sum([line.price_subtotal if line.account_id.account_type != 'asset_non_current' 
                        and line.tax_ids and not rec.pp_no else 0.0 for line in rec.invoice_line_ids])
                tax_amount = sum([line.tax_amount if line.account_id.account_type != 'asset_non_current' 
                        and line.tax_ids and not rec.pp_no else 0.0 for line in rec.invoice_line_ids])
                tax_amount_import = rec.import_vat or tax_amount_import
                taxable_purchase_import = tax_amount_import / 0.13 if tax_amount_import else 0.0
                
                
                asset_lines_total = sum([line.price_subtotal if line.account_id.account_type == 'asset_non_current'
                        and rec.import_vat else 0.0 for line in rec.invoice_line_ids])
                capital_purchase_import_vat = (rec.import_vat / amount_untaxed)*asset_lines_total if rec.import_vat else sum([line.tax_amount if line.account_id.account_type == 'asset_non_current' 
                        and line.tax_ids else 0.0 for line in rec.invoice_line_ids])
                capital_purchase_import = capital_purchase_import_vat / 0.13 if capital_purchase_import_vat else 0.0
                
                tax_amount_import = rec.import_vat - capital_purchase_import_vat or tax_amount_import if rec.import_vat else 0.0
                taxable_purchase_import = tax_amount_import / 0.13 if tax_amount_import else 0.0
                
                amount_total = non_taxable_purchase_import + taxable_purchase + taxable_purchase_import + capital_purchase_import

                
                
                sheet.write(row, 0, str(self.date_converter(rec.invoice_date).strftime('%Y.%m.%d')), data_line_no_bg)
                sheet.write(row, 1, str(rec.ref) if rec.ref else '', data_line_no_bg)
                sheet.write(row, 2, rec.pp_no if rec.pp_no else '', data_line_no_bg)
                sheet.write(row, 3, str(rec.partner_id.name), data_line_no_bg)
                sheet.write(row, 4, str(rec.partner_id.vat) if rec.partner_id.vat else '', format_number)
                sheet.write(row, 5, amount_total, format_monetary)
                sheet.write(row, 6, non_taxable_purchase_import, format_monetary)
                sheet.write(row, 7, taxable_purchase, format_monetary)
                sheet.write(row, 8, tax_amount, format_monetary)
                sheet.write(row, 9, taxable_purchase_import, format_monetary)
                sheet.write(row, 10, tax_amount_import, format_monetary)
                sheet.write(row, 11, capital_purchase_import, format_monetary)
                sheet.write(row, 12, capital_purchase_import_vat, format_monetary)
                
                grand_amount_untaxed += amount_untaxed
                grand_non_taxable_purchase_import += non_taxable_purchase_import
                grand_taxable_purchase += taxable_purchase
                grand_tax_amount += tax_amount
                grand_taxable_purchase_import += taxable_purchase_import
                grand_tax_amount_import += tax_amount_import
                grand_capital_purchase_import += capital_purchase_import
                grand_capital_purchase_import_vat += capital_purchase_import_vat
                
                row = row + 1 
            sheet.merge_range(row,0,row,4, 'कूल जम्मा', data_line_no_bg_center)
            sheet.write(row, 5, grand_amount_untaxed, format_monetary_bold)
            sheet.write(row, 6, grand_non_taxable_purchase_import, format_monetary_bold)
            sheet.write(row, 7, grand_taxable_purchase, format_monetary_bold)
            sheet.write(row, 8, grand_tax_amount, format_monetary_bold)
            sheet.write(row, 9, grand_taxable_purchase_import, format_monetary_bold)
            sheet.write(row, 10, grand_tax_amount_import, format_monetary_bold)
            sheet.write(row, 11, grand_capital_purchase_import, format_monetary_bold)
            sheet.write(row, 12, grand_capital_purchase_import_vat, format_monetary_bold)
        
          
    def print_vat_return_register(self, wizard_data, workbook, type, sheet):
        format_monetary = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'num_format': '#,##0.00', 'bold': False, 'border': True, 'border_color':'#808080'})
        format_monetary_bold = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 11, 'num_format': '#,##0.00', 'bold': True, 'border': True, 'border_color':'#808080'})
                
        invoices_out = self.env['account.move'].sudo().search(self.get_out_invoice_domain(wizard_data))
        invoices_out_refund = self.env['account.move'].sudo().search(self.get_out_refund_domain(wizard_data))
        invoices_in = self.env['account.move'].sudo().search(self.get_in_invoice_domain(wizard_data))
        invoices_in_refund = self.env['account.move'].sudo().search(self.get_in_refund_domain(wizard_data))

        row = 17
        grand_taxable_sale = grand_non_taxable_amount = grand_taxable_sale_vat = grand_sale_export_amount = 0.0
        grand_taxable_sale_return = grand_non_taxable_amount_return = grand_taxable_sale_vat_return = grand_sale_export_amount_return = 0.0
        grand_taxable_purchase = grand_tax_amount = grand_taxable_purchase_import = grand_tax_amount_import = grand_non_taxable_purchase = grand_non_taxable_purchase_import = 0.0
        grand_taxable_purchase_return = grand_tax_amount_return = grand_taxable_purchase_import_return = grand_tax_amount_import_return = grand_non_taxable_purchase_return = grand_non_taxable_purchase_import_return = 0.0
        
        
        if invoices_out:            
            for rec in invoices_out:
                taxable_amount = 0.0
                
                amount_untaxed = rec.amount_untaxed
                taxable_amount = sum([line.price_subtotal for line in rec.invoice_line_ids if line.tax_ids and not rec.pp_no])
                non_taxable_amount = sum([line.price_subtotal for line in rec.invoice_line_ids if not line.tax_ids and not rec.pp_no])
                tax_amount = rec.amount_tax if not rec.pp_no else 0.0
                export_amount = amount_untaxed if rec.pp_no else 0.0
                                
                
                grand_taxable_sale += taxable_amount
                grand_taxable_sale_vat += tax_amount
                grand_sale_export_amount += export_amount                
                grand_non_taxable_amount += non_taxable_amount
             
                
        if invoices_out_refund:            
            for rec in invoices_out_refund:
                taxable_amount = 0.0
                
                amount_untaxed = rec.amount_untaxed
                taxable_amount = sum([line.price_subtotal for line in rec.invoice_line_ids if line.tax_ids and not rec.pp_no])
                non_taxable_amount = sum([line.price_subtotal for line in rec.invoice_line_ids if not line.tax_ids and not rec.pp_no])
                tax_amount = rec.amount_tax if not rec.pp_no else 0.0
                export_amount = amount_untaxed if rec.pp_no else 0.0
                                
                
                grand_taxable_sale_return += taxable_amount
                grand_taxable_sale_vat_return += tax_amount
                grand_sale_export_amount_return += export_amount                
                grand_non_taxable_amount_return += non_taxable_amount
                
        
        if invoices_in:            
            for rec in invoices_in:
                tax_amount_import = 0.0
                
                amount_untaxed = rec.amount_untaxed
                non_taxable_purchase = sum([line.price_subtotal if not line.tax_ids and not rec.import_vat else 0.0 for line in rec.invoice_line_ids])
                non_taxable_purchase_import = sum([line.price_subtotal if not line.tax_ids and not rec.import_vat and rec.pp_no else 0.0 for line in rec.invoice_line_ids])
                
                
                taxable_purchase = sum([line.price_subtotal if line.account_id.account_type != 'asset_non_current' 
                        and line.tax_ids and not rec.pp_no else 0.0 for line in rec.invoice_line_ids])
                tax_amount = sum([line.tax_amount if line.account_id.account_type != 'asset_non_current' 
                        and line.tax_ids and not rec.pp_no else 0.0 for line in rec.invoice_line_ids])
                tax_amount_import = rec.import_vat or tax_amount_import
                taxable_purchase_import = tax_amount_import / 0.13 if tax_amount_import else 0.0
                
                
                asset_lines_total = sum([line.price_subtotal if line.account_id.account_type == 'asset_non_current'
                        and rec.import_vat else 0.0 for line in rec.invoice_line_ids])
                capital_purchase_import_vat = (rec.import_vat / amount_untaxed)*asset_lines_total if rec.import_vat else sum([line.tax_amount if line.account_id.account_type == 'asset_non_current' 
                        and line.tax_ids else 0.0 for line in rec.invoice_line_ids])
                capital_purchase_import = capital_purchase_import_vat / 0.13 if capital_purchase_import_vat else 0.0
                
                tax_amount_import = rec.import_vat - capital_purchase_import_vat or tax_amount_import if rec.import_vat else 0.0
                taxable_purchase_import = tax_amount_import / 0.13 if tax_amount_import else 0.0
                
                
                grand_taxable_purchase += taxable_purchase
                grand_tax_amount += tax_amount
                grand_taxable_purchase_import += taxable_purchase_import
                grand_tax_amount_import += tax_amount_import
                grand_non_taxable_purchase += non_taxable_purchase
                grand_non_taxable_purchase_import += non_taxable_purchase_import
                
                
        if invoices_in_refund:            
            for rec in invoices_in_refund:
                tax_amount_import = 0.0
                
                amount_untaxed = rec.amount_untaxed
                non_taxable_purchase = sum([line.price_subtotal if not line.tax_ids and not rec.import_vat else 0.0 for line in rec.invoice_line_ids])
                non_taxable_purchase_import = sum([line.price_subtotal if not line.tax_ids and not rec.import_vat and rec.pp_no else 0.0 for line in rec.invoice_line_ids])
                
                
                taxable_purchase = sum([line.price_subtotal if line.account_id.account_type != 'asset_non_current' 
                        and line.tax_ids and not rec.pp_no else 0.0 for line in rec.invoice_line_ids])
                tax_amount = sum([line.tax_amount if line.account_id.account_type != 'asset_non_current' 
                        and line.tax_ids and not rec.pp_no else 0.0 for line in rec.invoice_line_ids])
                tax_amount_import = rec.import_vat or tax_amount_import
                taxable_purchase_import = tax_amount_import / 0.13 if tax_amount_import else 0.0
                
                
                asset_lines_total = sum([line.price_subtotal if line.account_id.account_type == 'asset_non_current'
                        and rec.import_vat else 0.0 for line in rec.invoice_line_ids])
                capital_purchase_import_vat = (rec.import_vat / amount_untaxed)*asset_lines_total if rec.import_vat else sum([line.tax_amount if line.account_id.account_type == 'asset_non_current' 
                        and line.tax_ids else 0.0 for line in rec.invoice_line_ids])
                capital_purchase_import = capital_purchase_import_vat / 0.13 if capital_purchase_import_vat else 0.0
                
                tax_amount_import = rec.import_vat - capital_purchase_import_vat or tax_amount_import if rec.import_vat else 0.0
                taxable_purchase_import = tax_amount_import / 0.13 if tax_amount_import else 0.0
                
                
                grand_taxable_purchase_return += taxable_purchase
                grand_tax_amount_return += tax_amount
                grand_taxable_purchase_import_return += taxable_purchase_import
                grand_tax_amount_import_return += tax_amount_import
                grand_non_taxable_purchase_return += non_taxable_purchase
                grand_non_taxable_purchase_import_return += non_taxable_purchase_import
                
        final_sale_taxable = round(grand_taxable_sale - grand_taxable_sale_return, 0)
        final_sale_vat = round(grand_taxable_sale_vat - grand_taxable_sale_vat_return, 0)
        final_sale_export = round(grand_sale_export_amount, 0)
        final_non_taxable = round(grand_non_taxable_amount - grand_non_taxable_amount_return, 0)
        
        final_purchase_taxable = round(grand_taxable_purchase - grand_taxable_purchase_return, 0)
        final_tax_amount = round(grand_tax_amount - grand_tax_amount_return, 0)
        final_purchase_import_taxable = round(grand_taxable_purchase_import - grand_taxable_purchase_import_return, 0)
        final_purchase_import_vat = round(grand_tax_amount_import - grand_tax_amount_import_return, 0)
        final_non_taxable_purchase = round(grand_non_taxable_purchase - grand_non_taxable_purchase_return, 0)
        final_non_taxable_purchase_import = round(grand_non_taxable_purchase_import - grand_non_taxable_purchase_import_return, 0)
        
        total_purchase_tax = final_tax_amount + final_purchase_import_vat
        final_booked_vat = total_purchase_tax - final_sale_vat
        
        sheet.write(row, 1, final_sale_taxable, format_monetary)
        sheet.write(row, 5, final_sale_vat, format_monetary)
        sheet.write(row + 1, 1, final_sale_export, format_monetary)
        sheet.write(row + 2, 1, final_non_taxable, format_monetary)
        sheet.write(row + 5, 1, final_purchase_taxable, format_monetary)
        sheet.write(row + 5, 3, final_tax_amount, format_monetary)
        sheet.write(row + 6, 1, final_purchase_import_taxable, format_monetary)
        sheet.write(row + 6, 3, final_purchase_import_vat, format_monetary)
        sheet.write(row + 7, 1, final_non_taxable_purchase, format_monetary)
        sheet.write(row + 8, 1, final_non_taxable_purchase_import, format_monetary)
        sheet.write(row + 10, 3, '', format_monetary)
        sheet.write(row + 10, 5, '', format_monetary)

        sheet.write_formula(row + 11, 3,  '=D23 + D24 + D28', format_monetary, total_purchase_tax)
        sheet.write_formula(row + 11, 5,  '=F18 + F28', format_monetary,final_sale_vat)
        
        
        sheet.write(row + 12, 5, '=D29 - F29', format_monetary, final_booked_vat)
        sheet.write(row + 13, 5, '', format_monetary)
        sheet.write_formula(row + 14, 5, '=F30 + F31', format_monetary_bold, final_booked_vat)
            
        
    def print_count_tran_register(self, wizard_data, workbook, type, sheet):
        
        format_monetary_bold = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'num_format': '#,##0.00', 'bold': True, 'border': True})
        
        format_header_no_bg = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'center',  'border': True})
                
        invoices_out = self.env['account.move'].sudo().search_count(self.get_out_invoice_domain(wizard_data))
        invoices_out_refund = self.env['account.move'].sudo().search_count(self.get_out_refund_domain(wizard_data))
        invoices_in = self.env['account.move'].sudo().search_count(self.get_in_invoice_domain(wizard_data))
        invoices_in_refund = self.env['account.move'].sudo().search_count(self.get_in_refund_domain(wizard_data))
        
        
        sheet.write(4, 2, invoices_in, format_monetary_bold)
        sheet.write(5, 2, invoices_out_refund, format_monetary_bold)
        sheet.write(6, 2, invoices_in_refund, format_monetary_bold)
        sheet.write(7, 2, invoices_out, format_monetary_bold)
        
        
    def print_lacs_tran_register(self, wizard_data, workbook, type, sheet):
        row = 7
        format_monetary = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'num_format': '#,##0.00', 'bold': False, 'border': True})
        
        format_string = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'center',  'border': True})
        
        account_moves = self.env['account.move'].sudo().search(self.get_invoice_domain(wizard_data), order='partner_id')

        data_lst = []
        grouped_records = {k: list(v) for k, v in groupby(account_moves, key=lambda r: r.partner_id.id)}
        for rec in grouped_records:
            taxable_purchase = taxable_sale = 0.0
            partner = self.env['res.partner'].browse(rec)
            purchase, taxable_purchase = self.get_taxable_purchase(grouped_records[rec])
            sale, taxable_sale = self.get_taxable_sale(grouped_records[rec])
                        
            if purchase > 100000:
                data_lst.append({
                    'pan': partner.vat or '',
                    'name': partner.name,
                    'trade_name_type': 'E',
                    'sale_or_purchase': 'P',
                    'taxable': taxable_purchase or 0.0,
                    'exempted_amount': purchase - taxable_purchase
                })
            
            if sale > 100000:
                 data_lst.append({
                    'pan': partner.vat or '',
                    'name': partner.name,
                    'trade_name_type': 'E',
                    'sale_or_purchase': 'S',
                    'taxable': taxable_sale or 0.0,
                    'exempted_amount': sale - taxable_sale
                })
            
        
        for rec_lst in data_lst:
            sheet.write(row, 0, rec_lst.get('pan', ''), format_string)
            sheet.write(row, 1, rec_lst.get('name', ''), format_string)
            sheet.write(row, 2, rec_lst.get('trade_name_type', ''), format_string)
            sheet.write(row, 3, rec_lst.get('sale_or_purchase', ''), format_string)
            sheet.write(row, 4, rec_lst.get('taxable', 0.0), format_monetary)
            sheet.write(row, 5, rec_lst.get('exempted_amount', 0.0), format_monetary)
            row += 1

            
    def get_taxable_purchase(self, lst):
        purchase = 0.0
        purchase_return = 0.0
        purchase_taxable = 0.0
        purchase_return_taxable = 0.0
        
        for move in lst:
            if move.move_type not in ('in_invoice','in_refund'):
                continue
            
            
            purchase += move.amount_untaxed if move.move_type == 'in_invoice' else 0.0
            purchase_return += move.amount_untaxed if move.move_type == 'in_refund' else 0.0
            
            
            purchase_taxable += sum([line.price_subtotal if line.account_id.account_type != 'asset_non_current' 
                    and line.tax_ids and not move.pp_no and move.move_type == 'in_invoice' else 0.0 for line in move.invoice_line_ids])
            
            purchase_return_taxable += sum([line.price_subtotal if line.account_id.account_type != 'asset_non_current' 
                    and line.tax_ids and not move.pp_no and move.move_type == 'in_refund' else 0.0 for line in move.invoice_line_ids])    
        return (purchase - purchase_return), (purchase_taxable - purchase_return_taxable)
            
                    
    def get_taxable_sale(self, lst):
        sale = 0.0
        sale_return = 0.0
        sale_taxable = 0.0
        sale_return_taxable = 0.0
        
        
        for move in lst:
            if move.move_type not in ('out_invoice','out_refund'):
                continue
            
            sale += move.amount_untaxed if move.move_type == 'out_invoice' else 0.0
            sale_return += move.amount_untaxed if move.move_type == 'out_refund' else 0.0
            
            sale_taxable += sum([line.price_subtotal for line in move.invoice_line_ids if line.tax_ids and not move.pp_no and move.move_type == 'out_invoice'])
            sale_return_taxable += sum([line.price_subtotal for line in move.invoice_line_ids if line.tax_ids and not move.pp_no and move.move_type == 'out_refund'])            
        return (sale - sale_return), (sale_taxable - sale_return_taxable)
                
        
    def _get_time_interval(self, wizard_data):
        start_month = nepali_datetime.date.from_datetime_date(fields.Date.from_string(wizard_data.start_date))
        last_month = nepali_datetime.date.from_datetime_date(fields.Date.from_string(wizard_data.end_date))
        return start_month.strftime("%B")+' - '+last_month.strftime("%B")
       
       
    def print_header(self, wizard_data, workbook, type, sheet):
        
        # ======================================== Cell Format =========================================
        format_title = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 20, 'align': 'center', 'bold': True, 'border': True})
        format_header_no_bg = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 11, 'align': 'center',  'border': True})
        format_header_no_bg_bold = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'bold': True, 'align': 'center',  'border': True})
        format_header_bg_bold = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 11, 'bold': True, 'align': 'center',  'bg_color':'#e7e6e6', 'border': True})
        format_header_bg_sm = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 9, 'align': 'center',  'border': True, 'text_wrap': True,'bg_color':'#e7e6e6'})
        
        
        format_title_vat_return = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 15, 'align': 'center', 'valign': 'vcenter', 'bold': True, 'border': False, 'bg_color':'#dfe9f6'})
        format_header_no_bg_vt = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'center',  'border': False, 'valign': 'vcenter', 'bg_color':'#dfe9f6'})
        format_header_bg_sm_vt = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 9, 'align': 'left',  'border': False, 'text_wrap': True,'bg_color':'#dfe9f6'})
        format_header_bg_sm_bl_vt = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'left', 'bold': True, 'border': False, 'text_wrap': True,'bg_color':'#dfe9f6'})
        
        
        format_header_bg_sm_ylw_bl_vt = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'center', 'bold': True, 'border': False, 'text_wrap': True,'bg_color':'#f9edbe'})
        
        format_header_bg_sm_ylw_vt_left = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'left', 'bold': False, 'border': False, 'text_wrap': True,'bg_color':'#f9edbe'})
        format_header_bg_sm_ylw_bl_vt_left = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'left', 'bold': True, 'border': False, 'text_wrap': True,'bg_color':'#f9edbe'})
        format_header_bg_sm_ylw_bl_vt_left_big = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 12, 'align': 'left', 'bold': True, 'border': False, 'text_wrap': True,'bg_color':'#f9edbe'})
        format_title_count = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 15, 'align': 'center', 'valign': 'vcenter', 'bold': True, 'border': True, 'bg_color':'#dfe9f6'})
        format_header_no_bg_bold_right = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'bold': True, 'align': 'right',  'border': True})

        
    
        if type.default_code == 'sale':
            sheet.merge_range('A1:L2', type.string_type, format_title)
            sheet.merge_range('A3:L3', '(नियम २३ को उपनियम (१) को खण्ड  (ज) संग सम्बन्धित )', format_header_no_bg)
            sheet.merge_range('A4:L4', '', format_header_no_bg)
            company_pan = str(wizard_data.company_id.parent_id.vat) if wizard_data.company_id.parent_id else str(wizard_data.company_id.vat)
            # company_pan = str(wizard_data.company_id.vat) or ''
            company_name = wizard_data.company_id.name or ''
            report_year = str(nepali_datetime.date.from_datetime_date(fields.Date.from_string(wizard_data.end_date)).year)
            
            
            
            
            time_interval = self._get_time_interval(wizard_data)
            sheet.merge_range('A5:L5', 'करदाता दर्ता नं (PAN) : '+company_pan+'      करदाताको नाम : '+company_name
                              +'        साल : '+report_year+'    कर अवधि : '+time_interval, format_header_no_bg_bold)
            sheet.merge_range('A6:D6', 'बीजक', format_header_bg_bold)
            sheet.merge_range('G6:H6', 'करयोग्य बिक्री', format_header_bg_bold)
            sheet.merge_range('I6:L6', 'निकासी', format_header_bg_bold)
            sheet.write(6, 0, 'मिति', format_header_bg_sm)
            sheet.write(6, 1, 'बीजक नम्बर', format_header_bg_sm)
            sheet.write(6, 2, 'खरिदकर्ताको नाम', format_header_bg_sm)
            sheet.write(6, 3, 'खरिदकर्ताको स्थायी लेखा नम्बर', format_header_bg_sm)
            sheet.merge_range('E6:E7', 'जम्मा बिक्री / निकासी (रु)', format_header_bg_sm)
            sheet.merge_range('F6:F7', 'स्थानीय कर छुटको बिक्री  मूल्य (रु)', format_header_bg_sm)
            sheet.write(6, 6, 'मूल्य (रु)', format_header_bg_sm)
            sheet.write(6, 7, 'कर (रु)', format_header_bg_sm)
            sheet.write(6, 8, 'निकासी गरेको वस्तु वा सेवाको मूल्य (रु)', format_header_bg_sm) 
            sheet.write(6, 9, 'निकासी गरेको देश', format_header_bg_sm) 
            sheet.write(6, 10, 'निकासी प्रज्ञापनपत्र नम्बर', format_header_bg_sm) 
            sheet.write(6, 11, 'निकासी प्रज्ञापनपत्र मिति', format_header_bg_sm)  
            
            sheet.set_column('A6:A6', 10)
            sheet.set_column('B6:B6', 15)
            sheet.set_column('C6:C6', 25)
            sheet.set_column('D6:D6', 10)
            sheet.set_column('E6:E6', 10)
            sheet.set_column('F6:F6', 15)
            sheet.set_column('G6:G6', 12)
            sheet.set_column('H6:H6', 12)
            sheet.set_column('I6:I6', 12)
            sheet.set_column('J6:J6', 12)
            sheet.set_column('K6:K6', 10)
            sheet.set_column('L6:L6', 10)
            sheet.set_row(6, 30)

        
        if type.default_code == 'sale_return':
            sheet.merge_range('A1:H2', type.string_type, format_title)
            sheet.merge_range('A3:H3', '(नियम २३ को उपनियम (१) को खण्ड  (ज) संग सम्बन्धित )', format_header_no_bg)
            sheet.merge_range('A4:H4', '', format_header_no_bg)
            # company_pan = str(wizard_data.company_id.vat) or ''
            company_name = wizard_data.company_id.name or ''
            company_pan = str(wizard_data.company_id.parent_id.vat) if wizard_data.company_id.parent_id else str(wizard_data.company_id.vat)

            report_year = str(nepali_datetime.date.from_datetime_date(fields.Date.from_string(wizard_data.end_date)).year)
            time_interval = self._get_time_interval(wizard_data)
            sheet.merge_range('A5:H5', 'करदाता दर्ता नं (PAN) : '+company_pan+'      करदाताको नाम : '+company_name
                              +'        साल : '+report_year+'    कर अवधि : '+time_interval, format_header_no_bg_bold)
            sheet.merge_range('A6:D6', 'बीजक', format_header_bg_bold)
            sheet.merge_range('G6:H6', 'करयोग्य बिक्री', format_header_bg_bold)
            sheet.write(6, 0, 'मिति', format_header_bg_sm)
            sheet.write(6, 1, 'बीजक नम्बर', format_header_bg_sm)
            sheet.write(6, 2, 'खरिदकर्ताको नाम', format_header_bg_sm)
            sheet.write(6, 3, 'खरिदकर्ताको स्थायी लेखा नम्बर', format_header_bg_sm)
            sheet.merge_range('E6:E7', 'जम्मा फिर्ता (रु)', format_header_bg_sm)
            sheet.merge_range('F6:F7', 'स्थानीय कर छुटको फिर्ता  मूल्य (रु)', format_header_bg_sm)
            sheet.write(6, 6, 'मूल्य (रु)', format_header_bg_sm)
            sheet.write(6, 7, 'कर (रु)', format_header_bg_sm)
            
            sheet.set_column('A6:A6', 10)
            sheet.set_column('B6:B6', 15)
            sheet.set_column('C6:C6', 25)
            sheet.set_column('D6:D6', 10)
            sheet.set_column('E6:E6', 10)
            sheet.set_column('F6:F6', 15)
            sheet.set_column('G6:G6', 12)
            sheet.set_column('H6:H6', 12)
            sheet.set_row(6, 30)


        if type.default_code == 'purchase':
            sheet.merge_range('A1:M2', type.string_type, format_title)
            sheet.merge_range('A3:M3', '(नियम २३ को उपनियम (१) को खण्ड  (छ) संग सम्बन्धित )', format_header_no_bg)
            sheet.merge_range('A4:M4', '', format_header_no_bg)
            # company_pan = str(wizard_data.company_id.vat) or ''
            company_pan = str(wizard_data.company_id.parent_id.vat) if wizard_data.company_id.parent_id else str(wizard_data.company_id.vat)

            company_name = wizard_data.company_id.name or ''
            report_year = str(nepali_datetime.date.from_datetime_date(fields.Date.from_string(wizard_data.end_date)).year)
            time_interval = self._get_time_interval(wizard_data)
            sheet.merge_range('A5:M5', 'करदाता दर्ता नं (PAN) : '+company_pan+'      करदाताको नाम : '+company_name
                              +'        साल : '+report_year+'    कर अवधि : '+time_interval, format_header_no_bg_bold)
            sheet.merge_range('A6:E6', 'बीजक / प्रज्ञापनपत्र नम्बर', format_header_bg_bold)
            sheet.merge_range('H6:I6', 'करयोग्य खरिद (पूंजीगत बाहेक)', format_header_bg_bold)
            sheet.merge_range('J6:K6', 'करयोग्य पैठारी (पूंजीगत बाहेक)', format_header_bg_bold)
            sheet.merge_range('L6:M6', 'पूंजीगत करयोग्य खरिद / पैठारी', format_header_bg_bold)
            sheet.write(6, 0, 'मिति', format_header_bg_sm)
            sheet.write(6, 1, 'बीजक नं.', format_header_bg_sm)
            sheet.write(6, 2, 'प्रज्ञापनपत्र नं.', format_header_bg_sm)
            sheet.write(6, 3, 'आपूर्तिकर्ताको नाम', format_header_bg_sm)
            sheet.write(6, 4, 'आपूर्तिकर्ताको स्थायी लेखा नम्बर', format_header_bg_sm)
            sheet.merge_range('F6:F7', 'जम्मा खरिद मूल्य (रु)', format_header_bg_sm)
            sheet.merge_range('G6:G7', 'कर छुट हुने वस्तु वा सेवाको खरिद / पैठारी मूल्य (रु)', format_header_bg_sm)
            sheet.write(6, 7, 'मूल्य (रु)', format_header_bg_sm)
            sheet.write(6, 8, 'कर (रु)', format_header_bg_sm)
            sheet.write(6, 9, 'मूल्य (रु)', format_header_bg_sm)
            sheet.write(6, 10, 'कर (रु)', format_header_bg_sm)
            sheet.write(6, 11, 'मूल्य (रु)', format_header_bg_sm)
            sheet.write(6, 12, 'कर (रु)', format_header_bg_sm)
            sheet.set_column('A6:A6', 10)
            sheet.set_column('B6:B6', 10)
            sheet.set_column('C6:C6', 10)
            sheet.set_column('D6:D6', 20)
            sheet.set_column('E6:E6', 10)
            sheet.set_column('F6:F6', 8)
            sheet.set_column('G6:G6', 15)
            sheet.set_column('H6:H6', 12)
            sheet.set_column('I6:I6', 12)
            sheet.set_column('J6:J6', 12)
            sheet.set_column('K6:K6', 12)
            sheet.set_column('L6:L6', 12)
            sheet.set_column('M6:M6', 12)
            sheet.set_row(6, 30)                  
        
        
        if type.default_code == 'purchase_return':
            sheet.merge_range('A1:M2', type.string_type, format_title)
            sheet.merge_range('A3:M3', '(नियम २३ को उपनियम (१) को खण्ड  (छ) संग सम्बन्धित )', format_header_no_bg)
            sheet.merge_range('A4:M4', '', format_header_no_bg)
            # company_pan = str(wizard_data.company_id.vat) or ''
            company_pan = str(wizard_data.company_id.parent_id.vat) if wizard_data.company_id.parent_id else str(wizard_data.company_id.vat)

            company_name = wizard_data.company_id.name or ''
            report_year = str(nepali_datetime.date.from_datetime_date(fields.Date.from_string(wizard_data.end_date)).year)
            time_interval = self._get_time_interval(wizard_data)
            sheet.merge_range('A5:M5', 'करदाता दर्ता नं (PAN) : '+company_pan+'      करदाताको नाम : '+company_name
                              +'        साल : '+report_year+'    कर अवधि : '+time_interval, format_header_no_bg_bold)
            sheet.merge_range('A6:E6', 'बीजक / प्रज्ञापनपत्र नम्बर', format_header_bg_bold)
            sheet.merge_range('H6:I6', 'करयोग्य फिर्ता (पूंजीगत बाहेक)', format_header_bg_bold)
            sheet.merge_range('J6:K6', 'करयोग्य पैठारी फिर्ता (पूंजीगत बाहेक)', format_header_bg_bold)
            sheet.merge_range('L6:M6', 'पूंजीगत करयोग्य फिर्ता', format_header_bg_bold)
            sheet.write(6, 0, 'मिति', format_header_bg_sm)
            sheet.write(6, 1, 'बीजक नं.', format_header_bg_sm)
            sheet.write(6, 2, 'प्रज्ञापनपत्र नं.', format_header_bg_sm)
            sheet.write(6, 3, 'आपूर्तिकर्ताको नाम', format_header_bg_sm)
            sheet.write(6, 4, 'आपूर्तिकर्ताको स्थायी लेखा नम्बर', format_header_bg_sm)
            sheet.merge_range('F6:F7', 'जम्मा फिर्ता मूल्य (रु)', format_header_bg_sm)
            sheet.merge_range('G6:G7', 'कर छुट हुने वस्तु वा सेवाको फिर्ता मूल्य (रु)', format_header_bg_sm)
            sheet.write(6, 7, 'मूल्य (रु)', format_header_bg_sm)
            sheet.write(6, 8, 'कर (रु)', format_header_bg_sm)
            sheet.write(6, 9, 'मूल्य (रु)', format_header_bg_sm)
            sheet.write(6, 10, 'कर (रु)', format_header_bg_sm)
            sheet.write(6, 11, 'मूल्य (रु)', format_header_bg_sm)
            sheet.write(6, 12, 'कर (रु)', format_header_bg_sm)
            sheet.set_column('A6:A6', 10)
            sheet.set_column('B6:B6', 10)
            sheet.set_column('C6:C6', 10)
            sheet.set_column('D6:D6', 20)
            sheet.set_column('E6:E6', 10)
            sheet.set_column('F6:F6', 8)
            sheet.set_column('G6:G6', 15)
            sheet.set_column('H6:H6', 12)
            sheet.set_column('I6:I6', 12)
            sheet.set_column('J6:J6', 12)
            sheet.set_column('K6:K6', 12)
            sheet.set_column('L6:L6', 12)
            sheet.set_column('M6:M6', 12)
            sheet.set_row(6, 30)
        
        if type.default_code == 'vat_return':
            company = wizard_data.company_id
            # company_pan = str(wizard_data.company_id.vat) or ''
            company_pan = str(wizard_data.company_id.parent_id.vat) if wizard_data.company_id.parent_id else str(wizard_data.company_id.vat)

            company_name = wizard_data.company_id.name or ''
            company_address_lst = []
            
            if company.street:
                company_address_lst.append(company.street)
            if company.street2:
                company_address_lst.append(company.street2)
            if company.city:
                company_address_lst.append(company.city)
            if company.state_id:
                company_address_lst.append(company.state_id.name)
            if company.country_id:
                company_address_lst.append(company.country_id.name)
            
            company_addr = ', '.join(name for name in company_address_lst)
                
            report_year = str(nepali_datetime.date.from_datetime_date(fields.Date.from_string(wizard_data.end_date)).year)
            time_interval = self._get_time_interval(wizard_data)
            
            
            sheet.merge_range('A1:G1', 'अनुसुची - १०', format_header_no_bg_vt)
            sheet.merge_range('A2:G2', '(नियम २६ को उपनियम (१) संग सम्बन्धित)', format_header_no_bg_vt)
            sheet.merge_range('A3:G4', type.string_type, format_title_vat_return)
            sheet.merge_range('A5:G5', 'Your Submission No: _____________', format_header_no_bg_vt)
            sheet.merge_range('A6:G6', '', format_header_no_bg_vt)
            
            sheet.merge_range(6,0,6,6, 'वर्ष \महिना सम्बन्धि विवरण', format_header_bg_sm_bl_vt)
            sheet.merge_range(7,0,7,6,  'प्यान: '+ company_pan, format_header_bg_sm_vt)
            sheet.write(8, 0, 'वर्ष: '+report_year, format_header_bg_sm_vt)
            sheet.write(8, 1, 'महिना: '+time_interval, format_header_bg_sm_vt)
            sheet.merge_range(8,2,8,6,  '', format_header_bg_sm_vt)
            sheet.merge_range(9,0,9,6,'', format_header_bg_sm_bl_vt)
            
            
            sheet.merge_range(10, 0,10, 6, 'करदाताको विवरण', format_header_bg_sm_bl_vt)
            sheet.merge_range(11, 0,11, 6, 'नाम: '+company_name, format_header_bg_sm_vt)
            sheet.merge_range(12, 0,12, 6, 'ठेगाना: '+company_addr, format_header_bg_sm_vt)
            sheet.merge_range(13,0,13,6,'', format_header_bg_sm_bl_vt)
            sheet.merge_range(14, 0,14,6, 'करदाताको कारोवार विवरण', format_header_bg_sm_bl_vt)
            
            sheet.write(15, 0, 'कारोबार मूल्य', format_header_bg_sm_ylw_bl_vt)
            sheet.write(15, 1, 'कारोबार मूल्य', format_header_bg_sm_ylw_bl_vt)
            sheet.write(15, 2, '', format_header_bg_sm_ylw_bl_vt)
            sheet.write(15, 3, 'खरिदमा तिरेको कर क्रेडिट', format_header_bg_sm_ylw_bl_vt)
            sheet.write(15, 4, '', format_header_bg_sm_ylw_bl_vt)
            sheet.write(15, 5, 'बिक्रीमा संकलन गरेको कर डेबिट', format_header_bg_sm_ylw_bl_vt)
            sheet.write(15, 6, '', format_header_bg_sm_ylw_bl_vt)
            
            sheet.merge_range(16,0,16,6, '१. विक्री', format_header_bg_sm_ylw_bl_vt_left)
            sheet.write(17,0, '     १.१. कर लाग्ने बिक्री', format_header_bg_sm_ylw_vt_left)
            sheet.write(17,2, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(17,3, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(17,4, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(17,6, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(18,0, '     १.२. निकासी', format_header_bg_sm_ylw_vt_left)
            sheet.write(18,2, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(18,3, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(18,4, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(18,5, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(18,6, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(19,0, '     १.३. छुट विक्री', format_header_bg_sm_ylw_vt_left)
            sheet.write(19,2, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(19,3, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(19,4, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(19,5, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(19,6, '', format_header_bg_sm_ylw_vt_left)
            
            
            sheet.merge_range(20,0,20,6, 'Total VAT on Sales', format_header_bg_sm_ylw_bl_vt_left)
            sheet.merge_range(21,0,21,6, '२. खरिद पैठारी', format_header_bg_sm_ylw_bl_vt_left)
            sheet.write(22,0, '     २.१. कर लाग्ने खरीद', format_header_bg_sm_ylw_vt_left)
            sheet.write(22,2, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(22,4, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(22,5, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(22,6, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(23,0, '     २.२. कर लाग्ने पैठारी', format_header_bg_sm_ylw_vt_left)
            sheet.write(23,2, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(23,4, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(23,5, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(23,6, '', format_header_bg_sm_ylw_vt_left)
            
            
            
            sheet.write(24,0, '     २.३. छुट खरिद', format_header_bg_sm_ylw_vt_left)
            sheet.write(24,2, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(24,3, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(24,4, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(24,5, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(24,6, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(25,0, '     २.४. छुट पैठारी	', format_header_bg_sm_ylw_vt_left)
            sheet.write(25,2, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(25,3, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(25,4, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(25,5, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(25,6, '', format_header_bg_sm_ylw_vt_left)
            
            sheet.merge_range(26,0,26,6, '३. अन्य', format_header_bg_sm_ylw_bl_vt_left)
            sheet.write(27,0, '     ३.१. अन्य थपघट', format_header_bg_sm_ylw_vt_left)
            sheet.write(27,1, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(27,2, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(27,4, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(27,6, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(28,0, '४.जम्मा', format_header_bg_sm_ylw_bl_vt_left)
            sheet.write(28,1, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(28,2, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(28,4, '', format_header_bg_sm_ylw_vt_left)
            sheet.write(28,6, '', format_header_bg_sm_ylw_vt_left)      
            sheet.write(29,0, '५. डेविट-क्रेडिट (+ वा -)', format_header_bg_sm_ylw_bl_vt_left)
            sheet.merge_range(29,6,32, 6, '', format_header_bg_sm_ylw_bl_vt_left)
            sheet.merge_range(29,1,32,4, '', format_header_bg_sm_ylw_bl_vt_left)
            sheet.write(30,0, '६. गत महिनाको मिलान गर्न बांकी क्रेडिट', format_header_bg_sm_ylw_vt_left)
            sheet.write(31,0, '७. तिर्नु पर्ने कर रू.(५-६) (‌‌+ वा -)', format_header_bg_sm_ylw_bl_vt_left_big)
            sheet.write(32,0, '', format_header_bg_sm_ylw_bl_vt_left_big)
            sheet.write(32,5, '', format_header_bg_sm_ylw_bl_vt_left_big)

            
            
            sheet.set_column('A6:A6', 30)
            sheet.set_column('B6:B6', 18)
            sheet.set_column('C6:C6', 1)
            sheet.set_column('D6:D6', 18)
            sheet.set_column('E6:E6', 1)
            sheet.set_column('F6:F6', 18)
            sheet.set_column('G6:G6', 1)
            
            
        if type.default_code == 'count_tran':
            sheet.merge_range('B2:C4', type.string_type, format_title_count)
            sheet.write(4, 1, 'Purchase Bill Count : ', format_header_no_bg_bold_right)
            sheet.write(5, 1, 'Credit Note Count : ', format_header_no_bg_bold_right)
            sheet.write(6, 1, 'Debit Note Count : ', format_header_no_bg_bold_right)
            sheet.write(7, 1, 'Sales Invoice : ', format_header_no_bg_bold_right)
                
                
            sheet.set_column('A0:A0', 4)
            sheet.set_column('B1:B1', 20)
            sheet.set_column('C1:C1', 15)
            sheet.set_row(0, 20)
            
            
        if type.default_code == 'lacs_tran':
            sheet.merge_range('A1:F6', type.string_type, format_title_count)
            sheet.write(6, 0, 'PAN', format_header_no_bg_bold)
            sheet.write(6, 1, 'Name of Tax Payer', format_header_no_bg_bold)
            sheet.write(6, 2, 'Trade Name Type', format_header_no_bg_bold)
            sheet.write(6, 3, 'Purchase/Sale', format_header_no_bg_bold)
            sheet.write(6, 4, 'Taxable Amount', format_header_no_bg_bold)
            sheet.write(6, 5, 'Exempted Amount', format_header_no_bg_bold)
                
                
            sheet.set_column('A0:A0', 15)
            sheet.set_column('B0:B0', 25)
            sheet.set_column('C0:C0', 15)
            sheet.set_column('D0:D0', 15)
            sheet.set_column('E0:E0', 15)
            sheet.set_column('F0:F0', 15)

        
    def print_data(self, wizard_data, workbook, type, sheet):
        if type.default_code == 'sale':
            self.print_sale_register(wizard_data, workbook, type, sheet)
            
        if type.default_code == 'sale_return':
            self.print_sale_return_register(wizard_data, workbook, type, sheet)
            
        if type.default_code == 'purchase':
            self.print_purchase_register(wizard_data, workbook, type, sheet)
            
        if type.default_code == 'purchase_return':
            self.print_purchase_return_register(wizard_data, workbook, type, sheet)
            
        if type.default_code == 'vat_return':
            self.print_vat_return_register(wizard_data, workbook, type, sheet)
            
        if type.default_code == 'count_tran':
            self.print_count_tran_register(wizard_data, workbook, type, sheet)
            
        if type.default_code == 'lacs_tran':
            self.print_lacs_tran_register(wizard_data, workbook, type, sheet)
        
    
    def generate_xlsx_report(self, workbook, data, lines):
        wizard_data = self.env['ird.sales.purchase.report.ext.wizard'].browse(data['wizard_id'])
        for type in wizard_data.invoice_type:
            sheet = workbook.add_worksheet(type.string_type)
            sheet.hide_gridlines(2)
            self.print_header(wizard_data, workbook, type, sheet)
            self.print_data(wizard_data, workbook, type, sheet)
            
            # return {
            #     'type' : 'ir.action.act_windows',
            #     'view_model' : 'form',
            #     'res_model' : 'ird.sales.purchase.report.ext.wizard',
            #     'res_id': wizard_data.id
            # }

    
    def date_converter(self,ad_date):
        bs_date = nepali_datetime.date.from_datetime_date(fields.Date.from_string(ad_date))
        return bs_date
  