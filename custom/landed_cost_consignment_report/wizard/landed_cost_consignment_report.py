# -*- coding: utf-8 -*-
import xlwt
import base64
import calendar
from io import StringIO
from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
from datetime import datetime

import logging
_logger = logging.getLogger(__name__)


class LandedCostConsignmentReport(models.TransientModel):
    _name = "landed.cost.consigment.report"

    start_date = fields.Date(
        string='Start Date', required=True, default=datetime.today().replace(day=1))
    end_date = fields.Date(string="End Date", required=True, default=datetime.now(
    ).replace(day=calendar.monthrange(datetime.now().year, datetime.now().month)[1]))

    landedcost_data = fields.Char('Name',)
    file_name = fields.Binary('Landed Cost Excel Report', readonly=True)
    state = fields.Selection([('choose', 'choose'), ('get', 'get')],
                             default='choose')
    partner_id = fields.Many2many('res.partner', string='Vendor')
    origin = fields.Many2many('purchase.order', string='Source Document')

    _sql_constraints = [('check', 'CHECK((start_date <= end_date))',
                         "End date must be greater then start date")]


    def open_lc_table(self):
        report_search = self.env['landed.cost.report.pivot'].search([])
        if report_search:
            report_search.unlink()
        tree_view_id = self.env.ref(
            'landed_cost_consignment_report.view_landed_consignment_report_pivot_list').id
        form_view_id = self.env.ref(
            'landed_cost_consignment_report.view_landed_consignment_report_pivot_form').id
        pivot_view_id = self.env.ref(
            'landed_cost_consignment_report.view_landed_consignment_report_pivot_pivot').id

        ldata = self.env['stock.landed.cost'].search([('date', '>=', self.start_date), ('date', '<=', self.end_date),
                                                      ('state', '=', 'done')])
        record = []
        if ldata:
            for rec in ldata:
                record.append(rec)

            landed_product_rset = self.env['product.product'].search(
                [('landed_cost_ok', '=', True)], order="lc_seq asc")
            landed_cost_product_lst = []
            for landed_product in landed_product_rset:
                landed_cost_product_lst.append(landed_product.id)

            if record:
                for rec in record:
                    invoice_qty_count = 0

                    invoice_grand_total = 0
                    landed_cost_total = 0
                    r1 = self.env['landed.cost.report.pivot'].create({
                        'date': rec.date,
                    })
                    picking_rset = self.env['stock.picking'].search(
                        [('id', 'in', rec.picking_ids.ids)], limit=1)
                    if picking_rset:
                        if picking_rset.origin:
                            purchase_rset = self.env['purchase.order'].search(
                                [('name', '=', picking_rset.origin)], limit=1)

                            if purchase_rset:
                                r1.write({
                                    'invoice_ref': purchase_rset.partner_ref,
                                    'vendor_name': purchase_rset.partner_id.name,
                                    'fc_value': purchase_rset.amount_total,
                                    'currency_id': purchase_rset.currency_id.id,
                                })

                                invoice_rset = self.env['account.move'].search(
                                    [('id', 'in', purchase_rset.invoice_ids.ids), ('state', '=', 'posted'), ('move_type', '=', 'in_invoice')], limit=1)
                                if invoice_rset:
                                    r1.write({
                                        'invoice_ref': invoice_rset.ref,
                                    })

                                    currency_rset = self.env['res.currency'].search(
                                        [('id', '=', invoice_rset.currency_id.id)], limit=1)
                                    if currency_rset:
                                        if self.env.company.currency_id == invoice_rset.currency_id:
                                            exchange_rate = 1
                                            r1.write({
                                                'rate': exchange_rate,
                                            })
                                        else:
                                            currency_rate_rset = self.env['res.currency.rate'].search(
                                                [('name', '=', invoice_rset.date)], limit=1)
                                            if currency_rate_rset:
                                                exchange_rate = round(
                                                    1/currency_rate_rset.rate, 2)
                                                r1.write({
                                                    'rate': exchange_rate,
                                                })
                                            else:                                                
                                                exchange_rate = 1
                                        for line_rset in invoice_rset.invoice_line_ids:
                                            invoice_qty_count += line_rset.quantity
                                        r1.write({
                                            'qty': invoice_qty_count,
                                        })
                                        basic_amount = round(
                                                exchange_rate * invoice_rset.amount_total, 2)

                                        r1.write({
                                            'basic_amt': basic_amount,
                                            'discount': 0.0,
                                        })
                                        invoice_grand_total += basic_amount

                            col = 8
                            for lc in landed_cost_product_lst:
                                sum_lc_pdt = 0
                                ln1 = self.env['stock.landed.cost.lines'].search(
                                    [('cost_id', '=', rec.id), ('product_id', '=', lc)])
                                if ln1:
                                    for ln in ln1:
                                        sum_lc_pdt += ln.price_unit
                                    r1.write({
                                        str(ln1[0].product_id.lc_f_name.name): sum_lc_pdt,
                                    })
                    invoice_grand_total += rec.amount_total
                    landed_cost_total += rec.amount_total
                    r1.write({
                        'invoice_grand_total': invoice_grand_total,
                        'landed_cost_total': landed_cost_total
                    })

        action = {
            'type': 'ir.actions.act_window',
            'views': [
                    (pivot_view_id, 'pivot'),
                    (tree_view_id, 'list'),
                    (form_view_id, 'form'),

            ],
            'view_mode': 'list,form',
            'name': _('LC Consignment Report'),
            'res_model': 'landed.cost.report.pivot',
            'context': {'group_by': ['vendor_name']}
        }
        return action

    def action_landed_cost_consignment_report(self):
        workbook = xlwt.Workbook()

        # ===================== Stock Landed Cost Filtered Record ========================
        if self.partner_id and not self.origin:
            ldata = self.env['stock.landed.cost'].search([('date', '>=', self.start_date), 
                                                          ('date', '<=', self.end_date), 
                                                          ('picking_ids.partner_id', 'in', self.partner_id.ids),
                                                          ('state', '=', 'done')])
        elif self.origin and not self.partner_id:
            origin_list = []
            obj = self.env['purchase.order'].search([('id', 'in', self.origin.ids)])
            if obj:
                for lst in obj:
                    origin_list.append(lst.name)
            ldata = self.env['stock.landed.cost'].search([('date', '>=', self.start_date), ('date', '<=', self.end_date), 
                                                          ('picking_ids.origin', 'in', origin_list),
                                                          ('state', '=', 'done')])
        elif self.origin and self.partner_id:
            origin_list = []
            obj = self.env['purchase.order'].search([('id', 'in', self.origin.ids)])
            if obj:
                for lst in obj:
                    origin_list.append(lst.name)
            ldata = self.env['stock.landed.cost'].search([('date', '>=', self.start_date), ('date', '<=', self.end_date), ('picking_ids.origin', 'in', origin_list), ('picking_ids.partner_id', 'in', self.partner_id.ids),
                                                          ('state', '=', 'done')])
        else:
            ldata = self.env['stock.landed.cost'].search([('date', '>=', self.start_date), ('date', '<=', self.end_date),
                                                          ('state', '=', 'done')])
            
            
        #============================== Cell Format ===============================
        sheet = workbook.add_sheet('LandedCost001', cell_overwrite_ok=True)
        sheet.col(0).width = int(15*260)
        sheet.col(1).width = int(15*260)
        sheet.col(2).width = int(30*260)
        sheet.col(3).width = int(15*260)
        sheet.col(4).width = int(15*260)
        sheet.col(5).width = int(15*260)
        sheet.col(6).width = int(15*260)
        sheet.col(7).width = int(15*260)
        sheet.col(8).width = int(15*260)
        sheet.col(9).width = int(15*260)
        sheet.col(10).width = int(15*260)
        sheet.col(11).width = int(15*260)
        sheet.col(12).width = int(15*260)
        sheet.col(13).width = int(15*260)
        sheet.col(14).width = int(15*260)
        sheet.col(15).width = int(15*260)
        sheet.col(16).width = int(15*260)
        sheet.col(17).width = int(15*260)
        sheet.col(18).width = int(15*260)
        sheet.col(19).width = int(15*260)
        sheet.col(20).width = int(15*260)
        sheet.col(21).width = int(15*260)
        sheet.col(22).width = int(15*260)
        sheet.col(23).width = int(15*260)
        sheet.col(24).width = int(15*260)

        format0 = xlwt.easyxf(
            'font:height 500,bold True;pattern: pattern solid, fore_colour gray25;align: horiz center')
        format1 = xlwt.easyxf(
            'font:bold True;pattern: pattern solid, fore_colour gray25;align: horiz left')
        format11 = xlwt.easyxf(
            'font:bold True;pattern: pattern solid, fore_colour yellow;align: horiz left')

        format2 = xlwt.easyxf('font:bold True;align: horiz left')
        format3 = xlwt.easyxf('align: horiz left')

        # =================== Header ========================
        sheet.write_merge(0, 2, 0, 9, 'Landed Cost Report', format0)

        if ldata:
            file = StringIO()

            timestamp = str(datetime.today())
            row = 16
            
            # ================= Header Data ==================
            sheet.write(5, 0, "Company:", format1)
            sheet.write(5, 1, str(self.env.company.name), format2)
            sheet.write(6, 0, 'Report generated at:', format1)
            sheet.write(6, 1, timestamp, format2)

            # ================= Table column ==================
            sheet.write(15, 0, 'Date', format1)
            sheet.write(15, 1, 'Invoice', format1)
            sheet.write(15, 2, 'Vendor Name', format1)
            sheet.write(15, 3, 'FC Value', format1)
            sheet.write(15, 4, 'Currency', format1)
            sheet.write(15, 5, 'Exchange Rate', format1)
            sheet.write(15, 6, 'Qty', format1)
            sheet.write(15, 7, 'Purchase Amount', format1)
            sheet.write(15, 8, 'Discount', format1)
            col = 8
            
            
            landed_product_rset = self.env['product.product'].search([('landed_cost_ok', '=', True)], order="lc_seq asc")
            landed_cost_product_lst = []
            for landed_product in landed_product_rset:
                sheet.write(15, col, landed_product.name, format11)
                col += 1
                landed_cost_product_lst.append(landed_product.id)
                
                
            # ======================= Cell Data =======================
            # if record:
            fc_value_grand_total = 0
            invoice_qty_grand_total = 0
            basic_amount_grand_total = 0
            landed_cost_lst = []
            final_invoice_grand_total = 0
            purchase_orders = ldata.mapped('picking_ids').mapped('purchase_id')
            if purchase_orders:
                for rec in purchase_orders:
                    invoice_grand_total = exchange_rate = 0 
                    invoices = rec.invoice_ids
                    invoice = invoices[0] if invoices else False
                    
                    if invoice:
                        sheet.write(row, 0, str(invoice.invoice_date), format3)
                        sheet.write(row, 1, str(invoice.pp_no) if invoice.pp_no else '', format3)
                        sheet.write(row, 2, str(invoice.partner_id.name), format3)
                        sheet.write(row, 3, str(invoice.amount_total), format3)
                        fc_value_grand_total += invoice.amount_total
                        sheet.write(row, 4, str(invoice.currency_id.name), format3)
                        if self.env.company.currency_id == invoice.currency_id:
                            exchange_rate = 1
                        else:
                            exchange_rate = invoice.currency_id.sudo().rate_ids.filtered(lambda r:r.name == invoice.invoice_date).inverse_company_rate
                        exchange_rate = round(exchange_rate,2)
                        sheet.write(row, 5, str(exchange_rate), format3)
                        quantity = sum(invoice.invoice_line_ids.mapped('quantity'))
                        invoice_qty_grand_total += quantity
                        sheet.write(row, 6, str(quantity), format3)
                        amount_in_npr = round(exchange_rate * invoice.amount_total, 2)
                        invoice_grand_total += amount_in_npr
                        basic_amount_grand_total += amount_in_npr
                        sheet.write(row, 7, str(amount_in_npr), format3)
                        col = 8
                        cost_ids = self.env['stock.landed.cost'].sudo().search([('picking_ids','in',rec.picking_ids.ids)])
                        for lc in landed_cost_product_lst:
                            sum_lc_pdt = 0
                            ln1 = self.env['stock.landed.cost.lines'].search([('cost_id', 'in', cost_ids.ids), ('product_id', '=', lc)])

                            if ln1:
                                sum_lc_pdt = sum(ln1.mapped('price_unit'))
                                sheet.write(row, col, sum_lc_pdt, format3)
                                invoice_grand_total += sum_lc_pdt
                                landed_cost_lst.append({'col': col, 'sum_lc_pdt': sum_lc_pdt})
                                col += 1
                            else:
                                landed_cost_lst.append({'col': col, 'sum_lc_pdt': sum_lc_pdt})
                                col += 1
                        
                        sheet.write(15, col, "Total Landed Cost", format1)
                        sheet.write(row, col, invoice_grand_total, format3)
                        final_invoice_grand_total += invoice_grand_total
                        row = row + 1
                        
                row1 = row + 1      
                sheet.write(row1, 2, 'Grand Total', format1)
                sheet.write(row1, 3, fc_value_grand_total, format3)
                sheet.write(row1, 6, invoice_qty_grand_total, format3)
                sheet.write(row1, 7, basic_amount_grand_total, format3)
                sheet.write(row1, col, final_invoice_grand_total, format3)
                
                def sum_by_common_key(input_list, index_key='col'):
                    output_dict = {}
                    for d in input_list:
                        index = d[index_key]
                        if index not in output_dict:
                            output_dict[index] = {}
                        for k, v in d.items():
                            if k not in output_dict[index]:
                                output_dict[index][k] = v
                            elif k != index_key:
                                output_dict[index][k] += v
                    return output_dict.values()
                
                fnl_lst = sum_by_common_key(landed_cost_lst)
                
                for dict_item in fnl_lst:
                    sheet.write(row1, dict_item['col'], str(
                        dict_item['sum_lc_pdt']), format3)

            path = ("/tmp/Landed_Cost_Report.xls")
            workbook.save(path)
            file = open(path, "rb")
            file_data = file.read()
            out = base64.encodebytes(file_data)
            self.write({'state': 'get', 'file_name': out,
                       'landedcost_data': 'Landed_Cost_Report.xls'})
            return {
                'type': 'ir.actions.act_window',
                'res_model': 'landed.cost.consigment.report',
                'view_mode': 'form',
                'view_type': 'form',
                'res_id': self.id,
                'target': 'new',
            }
        else:
            raise UserError("Currently No LandedCost For This Data!!")


class LandedCostConsignmentDetailReport(models.TransientModel):
    _name = "landed.cost.consigment.detail.report"

    start_date = fields.Date(
        string='Start Date', required=True, default=datetime.today().replace(day=1))
    end_date = fields.Date(string="End Date", required=True, default=datetime.now(
    ).replace(day=calendar.monthrange(datetime.now().year, datetime.now().month)[1]))

    landedcost_detail_data = fields.Char('Name',)
    file_name = fields.Binary('Landed Cost Detail Excel Report', readonly=True)
    state = fields.Selection([('choose', 'choose'), ('get', 'get')],
                             default='choose')
    partner_id = fields.Many2many('res.partner', string='Vendor')
    origin = fields.Many2many('purchase.order', string='Source Document')

    _sql_constraints = [('check', 'CHECK((start_date <= end_date))',
                         "End date must be greater then start date")]

    def action_landed_cost_consignment_detail_report(self):
        workbook = xlwt.Workbook()
        
        # ===================== Stock Landed Cost Filtered Record ========================
        if self.partner_id and not self.origin:
            ldata = self.env['stock.landed.cost'].search([('date', '>=', self.start_date), 
                                                          ('date', '<=', self.end_date), 
                                                          ('picking_ids.partner_id', 'in', self.partner_id.ids),
                                                          ('state', '=', 'done')])
        elif self.origin and not self.partner_id:
            origin_list = []
            obj = self.env['purchase.order'].search([('id', 'in', self.origin.ids)])
            if obj:
                for lst in obj:
                    origin_list.append(lst.name)
            ldata = self.env['stock.landed.cost'].search([('date', '>=', self.start_date), ('date', '<=', self.end_date), 
                                                          ('picking_ids.origin', 'in', origin_list),
                                                          ('state', '=', 'done')])
        elif self.origin and self.partner_id:
            origin_list = []
            obj = self.env['purchase.order'].search([('id', 'in', self.origin.ids)])
            if obj:
                for lst in obj:
                    origin_list.append(lst.name)
            ldata = self.env['stock.landed.cost'].search([('date', '>=', self.start_date), ('date', '<=', self.end_date), ('picking_ids.origin', 'in', origin_list), ('picking_ids.partner_id', 'in', self.partner_id.ids),
                                                          ('state', '=', 'done')])
        else:
            ldata = self.env['stock.landed.cost'].search([('date', '>=', self.start_date), ('date', '<=', self.end_date),
                                                          ('state', '=', 'done')])


        sheet = workbook.add_sheet('LandedCost001', cell_overwrite_ok=True)
        sheet.col(0).width = int(15*260)
        sheet.col(1).width = int(15*260)
        sheet.col(2).width = int(30*260)
        sheet.col(3).width = int(15*260)
        sheet.col(4).width = int(15*260)
        sheet.col(5).width = int(15*260)
        sheet.col(6).width = int(15*260)
        sheet.col(7).width = int(15*260)
        sheet.col(8).width = int(15*260)
        sheet.col(9).width = int(15*260)
        sheet.col(10).width = int(15*260)
        sheet.col(11).width = int(15*260)
        sheet.col(12).width = int(15*260)
        sheet.col(13).width = int(15*260)
        sheet.col(14).width = int(15*260)
        sheet.col(15).width = int(15*260)
        sheet.col(16).width = int(15*260)
        sheet.col(17).width = int(15*260)
        sheet.col(18).width = int(15*260)
        sheet.col(19).width = int(15*260)
        sheet.col(20).width = int(15*260)
        sheet.col(21).width = int(15*260)
        sheet.col(22).width = int(15*260)
        sheet.col(23).width = int(15*260)
        sheet.col(24).width = int(15*260)

        format0 = xlwt.easyxf(
            'font:height 500,bold True;pattern: pattern solid, fore_colour gray25;align: horiz center')
        format1 = xlwt.easyxf(
            'font:bold True;pattern: pattern solid, fore_colour gray25;align: horiz left')
        format11 = xlwt.easyxf(
            'font:bold True;pattern: pattern solid, fore_colour yellow;align: horiz left')

        format2 = xlwt.easyxf('font:bold True;align: horiz left')
        format3 = xlwt.easyxf('align: horiz left')

        sheet.write_merge(0, 2, 0, 9, 'Landed Cost Report Product Wise', format0)

        if ldata:
            file = StringIO()

            timestamp = str(datetime.today())
            row = 16
            sheet.write(5, 0, "Company:", format1)
            sheet.write(5, 1, str(self.env.company.name), format2)
            sheet.write(6, 0, 'Report generated at:', format1)
            sheet.write(6, 1, timestamp, format2)

            sheet.write(15, 0, 'Date', format1)
            sheet.write(15, 1, 'Invoice', format1)
            sheet.write(15, 2, 'Vendor Name', format1)
            sheet.write(15, 3, 'Product Name', format1)
            sheet.write(15, 4, 'Currency', format1)
            sheet.write(15, 5, 'Qty', format1)
            sheet.write(15, 6, 'Exchange Rate', format1)
            sheet.write(15, 7, 'Unit Rate', format1)
            sheet.write(15, 8, 'Purchase Amount', format1)
            sheet.write(15, 9, 'Local Rate', format1)
            col = 10
            landed_product_rset = self.env['product.product'].search(
                [('landed_cost_ok', '=', True)], order="lc_seq asc")
            landed_cost_product_lst = []
            for landed_product in landed_product_rset:
                sheet.write(15, col, landed_product.name, format11)
                col += 1
                landed_cost_product_lst.append(landed_product.id)
                
            purchase_orders = ldata.mapped('picking_ids').mapped('purchase_id')
            
            if purchase_orders:
                for rec in purchase_orders:
                    exchange_rate = 0
                    product_lc_qty_total = 0
                    product_lc_basic_amt_total = 0
                    basic_amount_local_line_total = 0
                    product_lc_basic_amt_total = 0
                    product_lc_grand_total = 0
                    product_lc_local_amt_total = 0
                    
                    invoices = rec.invoice_ids
                    invoice = invoices[0] if invoices else False
                    cost_ids = self.env['stock.landed.cost'].sudo().search([('picking_ids','in',rec.picking_ids.ids)])
                    col_f = 0
                    
                    if invoice:
                        sheet.write(row, 0, str(invoice.invoice_date), format3)
                        sheet.write(row, 1, str(invoice.pp_no) if invoice.pp_no else '', format3)
                        sheet.write(row, 2, str(invoice.partner_id.name), format3)
                        if self.env.company.currency_id == invoice.currency_id:
                            exchange_rate = 1
                        else:
                            exchange_rate = invoice.currency_id.sudo().rate_ids.filtered(lambda r:r.name == invoice.invoice_date).inverse_company_rate
                        
                        row += 1
                        for line_rset in invoice.invoice_line_ids:
                            product_lc_total = 0

                            sheet.write(row, 3, str(line_rset.product_id.name), format3)
                            sheet.write(row, 5, str(line_rset.quantity), format3)
                            product_lc_qty_total += line_rset.quantity
                            sheet.write(row, 6, str(exchange_rate), format3)
                            basic_amount_line = round(line_rset.quantity * line_rset.price_unit, 2)
                            basic_local_total = round(exchange_rate * basic_amount_line, 2)
                            product_lc_basic_amt_total += basic_amount_line
                            product_lc_total += basic_local_total
                            sheet.write(row, 7, line_rset.price_unit, format3)
                            sheet.write(row, 8, basic_amount_line, format3)
                            basic_amount_local_line = round(exchange_rate * basic_amount_line, 2)
                            product_lc_local_amt_total += basic_amount_local_line
                            sheet.write(row, 9, basic_local_total, format3)
                            basic_amount_local_line_total += basic_local_total
                            
                            valuation_adjustment_lines = cost_ids.mapped('valuation_adjustment_lines')
                            
                            col1 = 10
                            col_f = 10
                            custom_lst = []
                            for ldc in landed_product_rset:
                                additional_cost = 0.0
                                addtional_value_lines = valuation_adjustment_lines.filtered(lambda r:r.product_id.id == line_rset.product_id.id and r.cost_line_id.product_id.id == ldc.id)
                                additional_cost = sum(addtional_value_lines.mapped('additional_landed_cost'))
                                sheet.write(row, col1, additional_cost, format3)
                                product_lc_total += additional_cost
                                custom_lst.append({
                                        'lc_product':  ldc.id,
                                        'additional_cost': additional_cost,

                                    })
                                col1 += 1
                                col_f += 1
                            sheet.write(15, col1, "Total Cost", format1)
                            sheet.write(row, col1, product_lc_total, format1)
                            sheet.write(15, col1 + 1, "Cost Per Unit", format1)
                            if line_rset.quantity == 0:
                                sheet.write(row, col1 + 1, product_lc_total, format1)
                            else:
                                sheet.write(row, col1 + 1, round(product_lc_total/line_rset.quantity, 2), format1)
                            product_lc_grand_total += product_lc_total
                            row += 1
                                
                    sheet.write(row, 4, str(invoice.currency_id.name) if invoice else '', format3)
                    sheet.write(row, 5, product_lc_qty_total, format1)
                    sheet.write(row, 8, product_lc_basic_amt_total, format1)
                    sheet.write(row, 9, product_lc_local_amt_total, format1)
                    sheet.write(row, col_f, product_lc_grand_total, format1)
                    sheet.write(row, col_f+1, round(product_lc_grand_total/product_lc_qty_total if product_lc_qty_total > 0.0 else 0.0, 2), format1)
                    row += 1

            path = ("/tmp/Landed_Cost_Report_Detail.xls")
            workbook.save(path)
            file = open(path, "rb")
            file_data = file.read()
            out = base64.encodebytes(file_data)
            self.write({'state': 'get', 'file_name': out,
                       'landedcost_detail_data': 'Landed_Cost_Report_Detail.xls'})
            return {
                'type': 'ir.actions.act_window',
                'res_model': 'landed.cost.consigment.detail.report',
                'view_mode': 'form',
                'view_type': 'form',
                'res_id': self.id,
                'target': 'new',
            }
        else:
            raise UserError("Currently No LandedCost For This Data!!")

    def open_lc_detail_table(self):
        report_search = self.env['landed.cost.report.pivot'].search([])
        if report_search:
            report_search.unlink()
        tree_view_id = self.env.ref(
            'landed_cost_consignment_report.view_landed_consignment_report_pivot_detail_list').id
        form_view_id = self.env.ref(
            'landed_cost_consignment_report.view_landed_consignment_report_pivot_detail_form').id
        pivot_view_id = self.env.ref(
            'landed_cost_consignment_report.view_landed_consignment_report_pivot_pivot_detail').id

        ldata = self.env['stock.landed.cost'].search([('date', '>=', self.start_date), ('date', '<=', self.end_date),
                                                      ('state', '=', 'done')])
        record = []
        if ldata:
            for rec in ldata:
                record.append(rec)

            landed_product_rset = self.env['product.product'].search(
                [('landed_cost_ok', '=', True)], order="lc_seq asc")
            landed_cost_product_lst = []
            for landed_product in landed_product_rset:
                landed_cost_product_lst.append(landed_product.id)

            for rec in record:
                lc_line_total = []
                r1 = self.env['landed.cost.report.pivot.detail'].create({
                    'date': rec.date,
                })

                picking_rset = self.env['stock.picking'].search(
                    [('id', 'in', rec.picking_ids.ids)], limit=1)
                if picking_rset:
                    if picking_rset.origin:
                        purchase_rset = self.env['purchase.order'].search(
                            [('name', '=', picking_rset.origin)], limit=1)

                        if purchase_rset:
                            custom_lst = []
                            product_lc_total = 0
                            product_lc_qty_total = 0
                            basic_amount_local_line_total = 0
                            product_lc_basic_amt_total = 0
                            product_lc_grand_total = 0
                            product_lc_local_amt_total = 0
                            invoice_rset = self.env['account.move'].search(
                                [('id', 'in', purchase_rset.invoice_ids.ids), ('state', '=', 'posted'), ('move_type', '=', 'in_invoice')], limit=1)
                            if invoice_rset:
                                currency_rset = self.env['res.currency'].search(
                                    [('id', '=', invoice_rset.currency_id.id)], limit=1)
                                if currency_rset:
                                    if self.env.company.currency_id == invoice_rset.currency_id:
                                        exchange_rate = 1
                                    else:
                                        currency_rate_rset = self.env['res.currency.rate'].search(
                                            [('name', '=', invoice_rset.date)], limit=1)
                                        if currency_rate_rset:
                                            exchange_rate = round(
                                                1/currency_rate_rset.rate, 2)
                                        else:
                                            exchange_rate = 1
                                            
                            r1.update({
                                'invoice_ref': invoice_rset.ref,
                                'partner_id': invoice_rset.partner_id.id
                            })


                            for line_rset in invoice_rset.invoice_line_ids:
                                r1.update({
                                    'product_id': line_rset.product_id.id,
                                    'qty': line_rset.quantity,
                                    'rate': exchange_rate
                                })
                                product_lc_qty_total += line_rset.quantity
                                basic_amount_line = round(
                                    line_rset.quantity * line_rset.price_unit, 2)

                                basic_local_total = round(
                                    exchange_rate * line_rset.price_unit, 2)
                                product_lc_basic_amt_total += basic_amount_line
                                product_lc_total += basic_amount_line
                                r1.update({
                                    'unit_price': line_rset.price_unit,
                                })
                                for eval_line in rec.valuation_adjustment_lines:
                                    if line_rset.product_id.id == eval_line.product_id.id:
                                        custom_lst.append({
                                            'lc_product':  eval_line.cost_line_id.product_id.id,
                                            'additional_cost': eval_line.additional_landed_cost,

                                        })
                                col1 = 10
                                for ldc in landed_cost_product_lst:

                                    for dec in custom_lst:
                                        if dec['lc_product'] == ldc:
                                            r1.update({
                                                'additional_landed_cost': dec['additional_cost'],
                                            })
                                            product_lc_total += dec['additional_cost']
                                    col1 += 1
                r1.update({
                    'currency_id': invoice_rset.currency_id.id,
                })

        action = {
            'type': 'ir.actions.act_window',
            'views': [
                    (pivot_view_id, 'pivot'),
                    (tree_view_id, 'list'),
                    (form_view_id, 'form'),

            ],
            'view_mode': 'list,form',
            'name': _('LC Consignment Report Detail'),
            'res_model': 'landed.cost.report.pivot.detail',
            'context': {'group_by': ['product_id']}
        }
        return action
