# -*- coding: utf-8 -*-

from odoo import models, fields, _
import datetime
from datetime import datetime, timedelta, date
import dateutil.parser
import pytz
import nepali_datetime
import logging

_logger = logging.getLogger(__name__)

class StockSummaryReportXls(models.AbstractModel):
    _name = 'report.stock_summary_report.stock_report.xlsx'
    _inherit = 'report.report_xlsx.abstract'
    _description ='Stock Summary Report'



    def generate_xlsx_report(self, workbook, data, lines):
        sheet = workbook.add_worksheet('Stock Summary')
        wizard_data = self.env['wizard.stock.summary'].browse(data['wizard_id'])
        self.print_header(wizard_data, workbook, sheet)
        self.print_data(wizard_data, workbook, sheet)


    def print_header(self, data, workbook, sheet):
        format_header = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'center', 'bold': True, 'font_color': 'white', 'border_color':'#A6A6A6','bg_color': '#006696', 'border': True})
        
        format_header_modify = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'center', 'bold': True, 'font_color': 'white', 'border_color':'#A6A6A6','bg_color': '#006696','border': True})

        format_header_no_bg = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'center', 'bold': True, 'border': True,'border_color':'#A6A6A6'})
        format_header_title = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 15, 'align': 'center', 'bold': True, 'border': True,'border_color':'#A6A6A6'})
        address = data.company_id.partner_id.contact_address
        user = self.env.user.name
        tz = pytz.timezone(self.env.user.tz) if self.env.user.tz else pytz.timezone("Asia/Kathmandu")
        time = pytz.utc.localize(datetime.now()).astimezone(tz)


        if data.is_report_title:
            #  If Manufacturing module has installed.
            
            if data.available_mrp:
                # Title And Header
                sheet.merge_range('A1:AB1', 'Stock Movement Valuation Report', format_header_title)
                sheet.merge_range('A2:AB2 ', address, format_header_no_bg)
                sheet.merge_range('A3:AB3', 'Location: ' + ', '.join([loc.display_name for loc in data.location_ids]), format_header_no_bg)
                date = self.date_converter(data.start_date, data.end_date)
                sheet.merge_range('A4:AB4', 'Report Period : '+date, format_header_no_bg)
                sheet.merge_range('A5:AB5', 'Generated On : ' + str(time.strftime(
                    "%d/%m/%Y, %I:%M:%S %p")) + "\t \t \t By:  " + str(user), format_header_no_bg)
                
                 # Column Header
                sheet.merge_range('A7:A8', 'Particulars', format_header)
                sheet.merge_range('B7:B8', 'UOM', format_header)
                sheet.merge_range('C7:E7', 'Opening Balance', format_header)
                sheet.merge_range('F7:G7', 'Purchase', format_header)
                sheet.merge_range('H7:I7', 'Purchase Return', format_header)
                sheet.merge_range('J7:K7', 'Sales', format_header)
                sheet.merge_range('L7:M7', 'Sales Return', format_header)
                sheet.merge_range('N7:O7', 'Manufacturing: Produced', format_header)
                sheet.merge_range('P7:Q7', 'Manufacturing: Consumed', format_header)
                sheet.merge_range('R7:S7', 'Transfer In', format_header)
                sheet.merge_range('T7:U7', 'Transfer Out', format_header)
                sheet.merge_range('V7:W7', 'Adjustment In', format_header)
                sheet.merge_range('X7:Y7', 'Adjustment Out', format_header)
                sheet.merge_range('Z7:AB7', 'Closing Balance', format_header)
                # sheet.merge_range('W7:X8', 'Remarks', format_header)
                sheet.write(7, 2, 'Qty.', format_header_modify)
                sheet.write(7, 3, 'Avg. Cost.', format_header_modify)
                sheet.write(7, 4, 'Total Cost', format_header_modify)
                
                sheet.write(7, 5, 'Qty.', format_header_modify)
                sheet.write(7, 6, 'Total Cost', format_header_modify)
                
                sheet.write(7, 7, 'Qty.', format_header_modify)
                sheet.write(7, 8, 'Total Cost', format_header_modify)
                
                sheet.write(7, 9, 'Qty.', format_header_modify)
                sheet.write(7, 10, 'Total Cost', format_header_modify)
                
                sheet.write(7, 11, 'Qty.', format_header_modify)
                sheet.write(7, 12, 'Total Cost', format_header_modify)
                
                sheet.write(7, 13, 'Qty.', format_header_modify)
                sheet.write(7, 14, 'Total Cost', format_header_modify)
                
                sheet.write(7, 15, 'Qty.', format_header_modify)
                sheet.write(7, 16, 'Total Cost', format_header_modify)
                
                sheet.write(7, 17, 'Qty.', format_header_modify)
                sheet.write(7, 18, 'Total Cost', format_header_modify)
                
                sheet.write(7, 19, 'Qty.', format_header_modify)
                sheet.write(7, 20, 'Total Cost', format_header_modify)
                
                sheet.write(7, 21, 'Qty.', format_header_modify)
                sheet.write(7, 22, 'Total Cost', format_header_modify)
                
                sheet.write(7, 23, 'Qty.', format_header_modify)
                sheet.write(7, 24, 'Total Cost', format_header_modify)
                
                sheet.write(7, 25, 'Qty.', format_header_modify)
                sheet.write(7, 26, 'Avg. Cost.', format_header_modify)
                sheet.write(7, 27, 'Total Cost', format_header_modify)
                sheet.write(7, 28, 'Barcode', format_header_modify)
                sheet.set_column('N7:O7',12)
                sheet.set_column('P7:Q7',12)
                sheet.set_column('AC7:AC7',15)
            else:
                 # Title And Header
                sheet.merge_range('A1:X1', 'Stock Movement Valuation Report', format_header_title)
                sheet.merge_range('A2:X2 ', address, format_header_no_bg)
                sheet.merge_range('A3:X3', 'Location: ' + ', '.join([loc.display_name for loc in data.location_ids]), format_header_no_bg)
                date = self.date_converter(data.start_date, data.end_date)
                sheet.merge_range('A4:X4', 'Report Period : '+date, format_header_no_bg)
                sheet.merge_range('A5:X5', 'Generated On : ' + str(time.strftime(
                    "%d/%m/%Y, %I:%M:%S %p")) + "\t \t \t By:  " + str(user), format_header_no_bg)
                
                 # Column Header
                sheet.merge_range('A7:A8', 'Particulars', format_header)
                sheet.merge_range('B7:B8', 'UOM', format_header)
                sheet.merge_range('C7:E7', 'Opening Balance', format_header)
                sheet.merge_range('F7:G7', 'Purchase', format_header)
                sheet.merge_range('H7:I7', 'Purchase Return', format_header)
                sheet.merge_range('J7:K7', 'Sales', format_header)
                sheet.merge_range('L7:M7', 'Sales Return', format_header)
                sheet.merge_range('N7:O7', 'Transfer In', format_header)
                sheet.merge_range('P7:Q7', 'Transfer Out', format_header)
                sheet.merge_range('R7:S7', 'Adjustment In', format_header)
                sheet.merge_range('T7:U7', 'Adjustment Out', format_header)
                sheet.merge_range('V7:X7', 'Closing Balance', format_header)
                sheet.write(7, 2, 'Qty.', format_header_modify)
                sheet.write(7, 3, 'Avg. Cost.', format_header_modify)
                sheet.write(7, 4, 'Total Cost', format_header_modify)
                
                sheet.write(7, 5, 'Qty.', format_header_modify)
                sheet.write(7, 6, 'Total Cost', format_header_modify)
                
                sheet.write(7, 7, 'Qty.', format_header_modify)
                sheet.write(7, 8, 'Total Cost', format_header_modify)
                
                sheet.write(7, 9, 'Qty.', format_header_modify)
                sheet.write(7, 10, 'Total Cost', format_header_modify)
                
                sheet.write(7, 11, 'Qty.', format_header_modify)
                sheet.write(7, 12, 'Total Cost', format_header_modify)
                
                sheet.write(7, 13, 'Qty.', format_header_modify)
                sheet.write(7, 14, 'Total Cost', format_header_modify)
                
                sheet.write(7, 15, 'Qty.', format_header_modify)
                sheet.write(7, 16, 'Total Cost', format_header_modify)
                
                sheet.write(7, 17, 'Qty.', format_header_modify)
                sheet.write(7, 18, 'Total Cost', format_header_modify)
                
                sheet.write(7, 19, 'Qty.', format_header_modify)
                sheet.write(7, 20, 'Total Cost', format_header_modify)
                
                sheet.write(7, 21, 'Qty.', format_header_modify)
                sheet.write(7, 22, 'Avg. Cost.', format_header_modify)
                sheet.write(7, 23, 'Total Cost', format_header_modify)
                sheet.write(7, 24, 'Barcode', format_header_modify)
                sheet.set_column('Y7:Y7',15)

            sheet.set_row(0,20)
            sheet.set_row(1,40)
            sheet.set_row(5,10)
        else:
            if data.available_mrp:                
                 # Column Header
                sheet.merge_range('A1:A2', 'Particulars', format_header)
                sheet.merge_range('B1:B2', 'UOM', format_header)
                sheet.merge_range('C1:E1', 'Opening Balance', format_header)
                sheet.merge_range('F1:G1', 'Purchase', format_header)
                sheet.merge_range('H1:I1', 'Purchase Return', format_header)
                sheet.merge_range('J1:K1', 'Sales', format_header)
                sheet.merge_range('L1:M1', 'Sales Return', format_header)
                sheet.merge_range('N1:O1', 'Manufacturing: Produced', format_header)
                sheet.merge_range('P1:Q1', 'Manufacturing: Consumed', format_header)
                sheet.merge_range('R1:S1', 'Transfer In', format_header)
                sheet.merge_range('T1:U1', 'Transfer Out', format_header)
                sheet.merge_range('V1:W1', 'Adjustment In', format_header)
                sheet.merge_range('X1:Y1', 'Adjustment Out', format_header)
                sheet.merge_range('Z1:AB1', 'Closing Balance', format_header)
                # sheet.merge_range('W7:X8', 'Remarks', format_header)
                sheet.write(1, 2, 'Qty.', format_header_modify)
                sheet.write(1, 3, 'Avg. Cost.', format_header_modify)
                sheet.write(1, 4, 'Total Cost', format_header_modify)
                
                sheet.write(1, 5, 'Qty.', format_header_modify)
                sheet.write(1, 6, 'Total Cost', format_header_modify)
                
                sheet.write(1, 7, 'Qty.', format_header_modify)
                sheet.write(1, 8, 'Total Cost', format_header_modify)
                
                sheet.write(1, 9, 'Qty.', format_header_modify)
                sheet.write(1, 10, 'Total Cost', format_header_modify)
                
                sheet.write(1, 11, 'Qty.', format_header_modify)
                sheet.write(1, 12, 'Total Cost', format_header_modify)
            
                sheet.write(1, 13, 'Qty.', format_header_modify)
                sheet.write(1, 14, 'Total Cost', format_header_modify)
                
                sheet.write(1, 15, 'Qty.', format_header_modify)
                sheet.write(1, 16, 'Total Cost', format_header_modify)
                
                sheet.write(1, 17, 'Qty.', format_header_modify)
                sheet.write(1, 18, 'Total Cost', format_header_modify)
                
                sheet.write(1, 19, 'Qty.', format_header_modify)
                sheet.write(1, 20, 'Total Cost', format_header_modify)
                
                sheet.write(1, 21, 'Qty.', format_header_modify)
                sheet.write(1, 22, 'Total Cost', format_header_modify)
                
                sheet.write(1, 23, 'Qty.', format_header_modify)
                sheet.write(1, 24, 'Total Cost', format_header_modify)
            
                sheet.write(1, 25, 'Qty.', format_header_modify)
                sheet.write(1, 26, 'Avg. Cost.', format_header_modify)
                sheet.write(1, 27, 'Total Cost', format_header_modify)
                sheet.write(1, 28, 'Barcode', format_header_modify)
                sheet.set_column('AC1:AC1',15)

                sheet.set_column('N7:O7',12)
                sheet.set_column('P7:Q7',12)
            else:                
                 # Column Header
                sheet.merge_range('A1:A2', 'Particulars', format_header)
                sheet.merge_range('B1:B2', 'UOM', format_header)
                sheet.merge_range('C1:E1', 'Opening Balance', format_header)
                sheet.merge_range('F1:G1', 'Purchase', format_header)
                sheet.merge_range('H1:I1', 'Purchase Return', format_header)
                sheet.merge_range('J1:K1', 'Sales', format_header)
                sheet.merge_range('L1:M1', 'Sales Return', format_header)
                sheet.merge_range('N1:O1', 'Transfer In', format_header)
                sheet.merge_range('P1:Q1', 'Transfer Out', format_header)
                sheet.merge_range('R1:S1', 'Adjustment In', format_header)
                sheet.merge_range('T1:U1', 'Adjustment Out', format_header)
                sheet.merge_range('V1:X1', 'Closing Balance', format_header)
                sheet.write(1, 2, 'Qty.', format_header_modify)
                sheet.write(1, 3, 'Avg. Cost.', format_header_modify)
                sheet.write(1, 4, 'Total Cost', format_header_modify)
                
                sheet.write(1, 5, 'Qty.', format_header_modify)
                sheet.write(1, 6, 'Total Cost', format_header_modify)
                
                sheet.write(1, 7, 'Qty.', format_header_modify)
                sheet.write(1, 8, 'Total Cost', format_header_modify)
                
                sheet.write(1, 9, 'Qty.', format_header_modify)
                sheet.write(1, 10, 'Total Cost', format_header_modify)
                
                sheet.write(1, 11, 'Qty.', format_header_modify)
                sheet.write(1, 12, 'Total Cost', format_header_modify)
                
                sheet.write(1, 13, 'Qty.', format_header_modify)
                sheet.write(1, 14, 'Total Cost', format_header_modify)
                
                sheet.write(1, 15, 'Qty.', format_header_modify)
                sheet.write(1, 16, 'Total Cost', format_header_modify)
                
                sheet.write(1, 17, 'Qty.', format_header_modify)
                sheet.write(1, 18, 'Total Cost', format_header_modify)
                
                sheet.write(1, 19, 'Qty.', format_header_modify)
                sheet.write(1, 20, 'Total Cost', format_header_modify)
                
                sheet.write(1, 21, 'Qty.', format_header_modify)
                sheet.write(1, 22, 'Avg. Cost.', format_header_modify)
                sheet.write(1, 23, 'Total Cost', format_header_modify)
                sheet.write(1, 24, 'Barcode', format_header_modify)
                sheet.set_column('Y1:Y1',15)

  
        sheet.set_column('A7:A7',50)
 
    def get_products(self, locations, branches):
        product_domain = [
            ('is_storable', '=', True),
            ('state', '=', 'done'),
            ('company_id', 'in', branches.ids),
            '|',
            ('location_id.id', 'in' ,locations.ids),
            ('location_dest_id.id', 'in' ,locations.ids)        ]
        product_move = self.env['stock.move'].sudo().search(product_domain, order='date asc')
        product_ids = product_move.mapped('product_id')
        return product_ids
 
 
    def get_records(self, data, locations, branches):
        '''
        @param start_date: start date
        @param end_date: end date
        @param location_id: location ID
        @param product_id: Product IDs
        @returns: recordset
        '''

        categories = False
        product_ids = self.get_products(locations, branches)
        
        if data.product_category:
            product_ids = product_ids.filtered(lambda r: r.categ_id.id in data.product_category.ids)
            
        if data.first_group_by == 'categ':
            categories = product_ids.mapped('categ_id')
        
        summary = []
        # start_date = datetime.combine(data.start_date, datetime.min.time())
        # end_date = datetime.combine(data.end_date, datetime.max.time())
        start_date = data.start_date
        end_date = data.end_date
        
        if product_ids:
            for product_id in product_ids:
                # ======================================== [Variable Initialization] ==========================
                domains = domain_opb = domain_opening_valuation = domain_closing_valuation = []
                opening = opening_value = closing = closing_value = 0.0
                sales_total_in = sale_total_out = sale_total_in_value = sale_total_out_value = 0
                purchase_total_in = purchase_total_out = purchase_total_in_value = purchase_total_out_value = 0
                transfer_total_in = transfer_total_in_value = transfer_total_out = transfer_total_out_value = 0
                adjustment_total_in = adjustment_total_out = adjustment_total_in_value = adjustment_total_out_value = 0
                mfd_total_in = mfd_total_out = mfd_total_in_value = mfd_total_out_value = 0
               
                # ======================================= [Stock Move Line] ========================== 
                domains = [
                    ('report_date', '>=', start_date),
                    ('report_date', '<=', end_date),
                    ('state', '=', 'done'),
                    ('product_id.id', '=', product_id.id),
                    '|',
                    ('location_id.id', 'in', locations.ids),
                    ('location_dest_id.id', 'in', locations.ids)                
                ]

                domain_opb = [
                    ('state', '=', 'done'),
                    ('product_id.id', '=', product_id.id),
                    '|',
                    ('location_id.id', 'in', locations.ids),
                    ('location_dest_id.id', 'in', locations.ids)                ]
                general_rec = self.env['stock.move.line'].sudo().search(domains, order='date asc')
                opening_move_line = self.env['stock.move.line'].sudo().search(domain_opb, order='date asc')

                # ================================ [Stock Valuation Layer] =========================     
                domain_opening_valuation = [
                    ('report_date', '<', start_date),
                    ('product_id.id', '=', product_id.id),
                    ('company_id','in', branches.ids)
                ]
                domain_closing_valuation = [
                    ('report_date', '<=', end_date),
                    ('report_date', '>=', start_date),
                    ('product_id.id', '=', product_id.id),
                    ('company_id','in', branches.ids)
                ]
                valuation_line = self.env['stock.valuation.layer'].search(domain_closing_valuation)
                
                
                # ======================================== [Opening Balance] =========================
                opening_record = opening_move_line.filtered(lambda r: r.report_date < start_date)
                opening_valuation_line = self.env['stock.valuation.layer'].sudo().search(domain_opening_valuation)
                opening = self.get_inQty(opening_record,locations) - self.get_OutQty(opening_record,locations)
                opening_value = sum(line.value for line in opening_valuation_line)
            
                                    
                # ========================================== [PURCHASE] ========================================= 
                purchase_rec_in = general_rec.filtered(lambda r: r.location_dest_id.id in locations.ids and r.location_id.usage == 'supplier')
                purchase_rec_out = general_rec.filtered(lambda r: r.location_id.id in locations.ids and r.location_dest_id.usage == 'supplier')
            
                for record in purchase_rec_in:
                    purchase_total_in += record.product_uom_id._compute_quantity(record.quantity, record.product_id.uom_id)

                for record in purchase_rec_out:
                    purchase_total_out += record.product_uom_id._compute_quantity(record.quantity, record.product_id.uom_id)
                    
                purchase_total_in_value += sum(layer.value for layer in valuation_line.filtered(lambda r: r.stock_move_id.location_dest_id.id in locations.ids and r.stock_move_id.location_id.usage == 'supplier'))
                purchase_total_out_value += sum(layer.value for layer in valuation_line.filtered(lambda r: r.stock_move_id.location_id.id in locations.ids and r.stock_move_id.location_dest_id.usage == 'supplier')) 
                    
                    
                # ========================================== [SALES] ================================
                sale_rec_in = general_rec.filtered(lambda r: r.location_dest_id.id in locations.ids and r.location_id.usage == 'customer')
                sale_rec_out = general_rec.filtered(lambda r: r.location_id.id in locations.ids and r.location_dest_id.usage == 'customer')

                for record in sale_rec_in:
                    sales_total_in += record.product_uom_id._compute_quantity(record.quantity, record.product_id.uom_id)

                for record in sale_rec_out:
                    sale_total_out += record.product_uom_id._compute_quantity(record.quantity, record.product_id.uom_id)
                
                sale_total_in_value += sum(layer.value for layer in valuation_line.filtered(lambda r: r.stock_move_id.location_dest_id.id in locations.ids and r.stock_move_id.location_id.usage == 'customer'))
                sale_total_out_value += sum(layer.value for layer in valuation_line.filtered(lambda r: r.stock_move_id.location_id.id in locations.ids and r.stock_move_id.location_dest_id.usage == 'customer'))
                    
                    
                    
                # =========================================== [TRANSFER] ================================                
                for record in (general_rec.filtered(lambda r: r.location_dest_id.id in locations.ids and r.location_id.usage == 'transit')):
                    total_in_stock = record.product_uom_id._compute_quantity(record.quantity, record.product_id.uom_id)
                    transfer_total_in += total_in_stock

                for record in (general_rec.filtered(lambda r: r.location_id.id in locations.ids and r.location_dest_id.usage == 'transit')):
                    total_out_stock = record.product_uom_id._compute_quantity(record.quantity, record.product_id.uom_id)
                    transfer_total_out += total_out_stock
                
                transfer_total_in_value += sum(layer.value for layer in valuation_line.filtered(lambda r: r.stock_move_id.location_dest_id.id in locations.ids and r.stock_move_id.location_id.usage == 'transit'))
                transfer_total_out_value += sum(layer.value for layer in valuation_line.filtered(lambda r: r.stock_move_id.location_id.id in locations.ids and r.stock_move_id.location_dest_id.usage == 'transit'))
                        
                
                # ============================================ [ADJUSTMENT] ================================
                adjustment_rec_in = general_rec.filtered(lambda r: r.location_dest_id.id in locations.ids and r.location_id.usage == 'inventory')
                adjustment_rec_out = general_rec.filtered(lambda r: r.location_id.id in locations.ids and r.location_dest_id.usage == 'inventory')

                for record in adjustment_rec_in:
                    adjustment_total_in += record.product_uom_id._compute_quantity(record.quantity, record.product_id.uom_id)

                for record in adjustment_rec_out:
                    adjustment_total_out += record.product_uom_id._compute_quantity(record.quantity, record.product_id.uom_id)
                    
                adjustment_total_in_value += sum(layer.value for layer in valuation_line.filtered(lambda r: r.stock_move_id.location_dest_id.id in locations.ids and r.stock_move_id.location_id.usage == 'inventory' or (not r.stock_move_id and r.value > 0.0)))
                adjustment_total_out_value += sum(layer.value for layer in valuation_line.filtered(lambda r: r.stock_move_id.location_id.id in locations.ids and r.stock_move_id.location_dest_id.usage == 'inventory' or (not r.stock_move_id and r.value < 0.0)))
                
                    
                
                # ================================= [Manufacturing] =======================
                if data.available_mrp:
                    mfd_rec_in = general_rec.filtered(lambda r: r.location_dest_id.id in locations.ids and r.location_id.usage == 'production')
                    mfd_rec_out = general_rec.filtered(lambda r: r.location_id.id in locations.ids and r.location_dest_id.usage == 'production')
                    
                    for record in mfd_rec_in:
                        mfd_total_in += record.product_uom_id._compute_quantity(record.quantity, record.product_id.uom_id)

                    for record in mfd_rec_out:
                        mfd_total_out += record.product_uom_id._compute_quantity(record.quantity, record.product_id.uom_id)

                    mfd_total_in_value += sum([layer.value for layer in valuation_line.filtered(lambda r: r.stock_move_id.location_dest_id.id in locations.ids and r.stock_move_id.location_id.usage == 'production')])
                    mfd_total_out_value += sum([layer.value for layer in valuation_line.filtered(lambda r: r.stock_move_id.location_id.id in locations.ids and r.stock_move_id.location_dest_id.usage == 'production')]) 
                        
                
                # ======================[CLOSING STOCK]==============
                closing = opening + sales_total_in - sale_total_out + purchase_total_in - purchase_total_out + transfer_total_in - transfer_total_out + adjustment_total_in - adjustment_total_out
                closing_value = opening_value + sale_total_in_value + sale_total_out_value + purchase_total_in_value + purchase_total_out_value + adjustment_total_in_value + adjustment_total_out_value + transfer_total_in_value + transfer_total_out_value
                                    
                if data.available_mrp:
                    closing += mfd_total_in - mfd_total_out
                    closing_value += mfd_total_in_value + mfd_total_out_value
                # # ============================== [Return Data To Print] ===================================
                summary.append({
                    'product': product_id.display_name,
                    'product_name': product_id.name,
                    'product_uom': product_id.uom_id.name,
                    'opening': opening,
                    'avg_cost': opening_value / opening if opening else 0.0,
                    'opening_value': opening_value,
                    'sales_total_in':sales_total_in,
                    'sales_total_in_value':sale_total_in_value,
                    'sale_total_out':sale_total_out,
                    'sale_total_out_value': sale_total_out_value,
                    'purchase_total_in':purchase_total_in,
                    'purchase_total_in_value':purchase_total_in_value,
                    'purchase_total_out':purchase_total_out,
                    'purchase_total_out_value':purchase_total_out_value,
                    'transfer_total_in':transfer_total_in,
                    'transfer_total_in_value':transfer_total_in_value,
                    'transfer_total_out':transfer_total_out,
                    'transfer_total_out_value':transfer_total_out_value,
                    'mfd_total_in':mfd_total_in,
                    'mfd_total_in_value':mfd_total_in_value,
                    'mfd_total_out':mfd_total_out,
                    'mfd_total_out_value':mfd_total_out_value,
                    'adjustment_total_in':adjustment_total_in,
                    'adjustment_total_in_value':adjustment_total_in_value,
                    'adjustment_total_out':adjustment_total_out,
                    'adjustment_total_out_value':adjustment_total_out_value,
                    'closing': closing,
                    'unit_cost': closing_value / closing if closing else 0.0,
                    'closing_value': closing_value,
                    'categ_id': product_id.categ_id.id,
                    'barcode':product_id.barcode if product_id.barcode else ''
                })
        return summary, categories


    def print_data(self, data, workbook, sheet):
        # ========================== [Cell Format] =================================
        format_total_string = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'center', 'bold': True, 'font_color': 'white', 'border_color':'#A6A6A6','bg_color': '#006696', 'border': True})
        format_string = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'left', 'bold': False, 'border_color':'#A6A6A6','border': True})
        format_numeric = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'num_format': '#,##0.00', 'bold': False, 'border_color':'#A6A6A6','border': True})

        category_name_format = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'left', 'bold': True, 'font_color': 'white', 'border_color':'#A6A6A6','bg_color': '#006696', 'border': True})
        remark_format = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'center', 'bold': True, 'bg_color': 'silver', 'border': True})
        category_format_numeric = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'num_format': '#,##0.00', 'bold': True, 'font_color': 'white', 'border_color':'#A6A6A6','bg_color': '#006696', 'border': True})
        
        first_group_by = data.first_group_by
        branches = data.company_id if data.company_id else self.env['res.company'].sudo().search([('parent_id','!=',False)])
        location_ids = data.location_ids if data.location_ids else self.env['stock.location'].sudo().search([('usage','=','internal'),('company_id','in', branches.ids)])

        if first_group_by:
            self.print_category_wise(data, sheet, category_name_format, remark_format, format_string, format_numeric, format_total_string, category_format_numeric)
        else:
            row = 0
            grand_total_opening = grand_total_sales_total_in = grand_total_sale_total_out = grand_total_purchase_total_in = grand_total_purchase_total_out = 0
            grand_total_closing= grand_total_transfer_total_in = grand_total_transfer_total_out = grand_total_adjustment_total_in = grand_total_adjustment_total_out = 0
            grand_total_closing_valuation = grand_total_opening_value = grand_total_sales_total_in_value = grand_total_sale_total_out_value = 0
            grand_total_purchase_total_in_value = grand_total_purchase_total_out_value = grand_total_adjustment_total_in_value = grand_total_adjustment_total_out_value = 0
            grand_total_transfer_total_in_value = grand_total_transfer_total_out_value = 0
            grand_total_mfd_total_in = grand_total_mfd_total_out = grand_total_mfd_total_value_in = grand_total_mfd_total_value_out = 0

            
            if data.is_report_title:
                row = 8
            else:
                row = 2
    
            records, categories = self.get_records(data, location_ids, branches)
  
            if records:
                if data.available_mrp:
                    for summary in records:
                        if not data.show_zero_stock and not self.check_zero_moves(summary):
                            continue
                        sheet.write(row, 0, summary['product'], format_string)
                        sheet.write(row, 1, summary['product_uom'], format_string)
                        sheet.write(row, 2, summary['opening'], format_numeric)
                        sheet.write(row, 3, summary['avg_cost'], format_numeric)
                        sheet.write(row, 4, summary['opening_value'], format_numeric)
                        
                        sheet.write(row, 5, summary['purchase_total_in'], format_numeric)
                        sheet.write(row, 6, summary['purchase_total_in_value'], format_numeric)
                        sheet.write(row, 7, summary['purchase_total_out'], format_numeric)
                        sheet.write(row, 8, summary['purchase_total_out_value'], format_numeric)
                        
                        sheet.write(row, 9, summary['sale_total_out'], format_numeric)
                        sheet.write(row, 10, summary['sale_total_out_value'], format_numeric)
                        sheet.write(row, 11, summary['sales_total_in'], format_numeric)
                        sheet.write(row, 12, summary['sales_total_in_value'], format_numeric)
    

                        sheet.write(row, 13, summary['mfd_total_in'], format_numeric)
                        sheet.write(row, 14, summary['mfd_total_in_value'], format_numeric)
                        sheet.write(row, 15, summary['mfd_total_out'], format_numeric)
                        sheet.write(row, 16, summary['mfd_total_out_value'], format_numeric)
                        
                        
                        sheet.write(row, 17, summary['transfer_total_in'], format_numeric)
                        sheet.write(row, 18, summary['transfer_total_in_value'], format_numeric)
                        sheet.write(row, 19, summary['transfer_total_out'], format_numeric)
                        sheet.write(row, 20, summary['transfer_total_out_value'], format_numeric)
                        
                        sheet.write(row, 21, summary['adjustment_total_in'], format_numeric)
                        sheet.write(row, 22, summary['adjustment_total_in_value'], format_numeric)
                        sheet.write(row, 23, summary['adjustment_total_out'], format_numeric)
                        sheet.write(row, 24, summary['adjustment_total_out_value'], format_numeric)
                        
                        sheet.write(row, 25, summary['closing'], format_numeric)
                        sheet.write(row, 26, summary['unit_cost'], format_numeric)
                        sheet.write(row, 27, summary['closing_value'], format_numeric)
                        sheet.write(row, 28, summary['barcode'], format_string)
                        
                        grand_total_opening = grand_total_opening + summary['opening']
                        grand_total_opening_value = grand_total_opening_value + summary['opening_value']
                        grand_total_sales_total_in = grand_total_sales_total_in + summary['sales_total_in']
                        grand_total_sales_total_in_value = grand_total_sales_total_in_value + summary['sales_total_in_value']
                        grand_total_sale_total_out = grand_total_sale_total_out + summary['sale_total_out']
                        grand_total_sale_total_out_value = grand_total_sale_total_out_value + summary['sale_total_out_value']
                        grand_total_purchase_total_in = grand_total_purchase_total_in + summary['purchase_total_in']
                        grand_total_purchase_total_in_value = grand_total_purchase_total_in_value + summary['purchase_total_in_value']
                        grand_total_purchase_total_out = grand_total_purchase_total_out + summary['purchase_total_out']
                        grand_total_purchase_total_out_value = grand_total_purchase_total_out_value + summary['purchase_total_out_value']
                        grand_total_transfer_total_in = grand_total_transfer_total_in + summary['transfer_total_in']
                        grand_total_transfer_total_out = grand_total_transfer_total_out + summary['transfer_total_out']
                        grand_total_transfer_total_in_value = grand_total_transfer_total_in_value + summary['transfer_total_in_value']
                        grand_total_transfer_total_out_value = grand_total_transfer_total_out_value + summary['transfer_total_out_value']
                        grand_total_mfd_total_in = grand_total_mfd_total_in + summary['mfd_total_in']
                        grand_total_mfd_total_out = grand_total_mfd_total_out + summary['mfd_total_out']
                        grand_total_mfd_total_value_in = grand_total_mfd_total_value_in + summary['mfd_total_in_value']
                        grand_total_mfd_total_value_out = grand_total_mfd_total_value_out + summary['mfd_total_out_value']
                        grand_total_adjustment_total_in = grand_total_adjustment_total_in + summary['adjustment_total_in']
                        grand_total_adjustment_total_in_value = grand_total_adjustment_total_in_value + summary['adjustment_total_in_value']
                        grand_total_adjustment_total_out = grand_total_adjustment_total_out + summary['adjustment_total_out']
                        grand_total_adjustment_total_out_value = grand_total_adjustment_total_out_value + summary['adjustment_total_out_value']
                        grand_total_closing = grand_total_closing + summary['closing']
                        grand_total_closing_valuation = grand_total_closing_valuation + summary['closing_value']
                        
                        row = row + 1
                        
                    # ****************************************[GRAND TOTAL]****************************
                    grand_avg_cost = grand_total_opening_value / grand_total_opening if grand_total_opening else 0.0
                    grand_unit_cost = grand_total_closing_valuation / grand_total_closing if grand_total_closing else 0.0
                    sheet.write(row, 0, "Grand Total", format_total_string)
                    sheet.write(row, 2, grand_total_opening, category_format_numeric)
                    sheet.write(row, 3, grand_avg_cost, category_format_numeric)
                    sheet.write(row, 4, grand_total_opening_value, category_format_numeric)
                    
                    sheet.write(row, 5, grand_total_purchase_total_in, category_format_numeric)
                    sheet.write(row, 6, grand_total_purchase_total_in_value, category_format_numeric)
                    sheet.write(row, 7, grand_total_purchase_total_out, category_format_numeric)
                    sheet.write(row, 8, grand_total_purchase_total_out_value, category_format_numeric)

                    sheet.write(row, 9, grand_total_sale_total_out, category_format_numeric)
                    sheet.write(row, 10, grand_total_sale_total_out_value, category_format_numeric)
                    sheet.write(row, 11, grand_total_sales_total_in, category_format_numeric)
                    sheet.write(row, 12, grand_total_sales_total_in_value, category_format_numeric)
                    
                    sheet.write(row, 13, grand_total_mfd_total_in, category_format_numeric)
                    sheet.write(row, 14, grand_total_mfd_total_value_in, category_format_numeric)
                    sheet.write(row, 15, grand_total_mfd_total_out, category_format_numeric)
                    sheet.write(row, 16, grand_total_mfd_total_value_out, category_format_numeric)
                    
                    sheet.write(row, 17, grand_total_transfer_total_in, category_format_numeric)
                    sheet.write(row, 18, grand_total_transfer_total_in_value, category_format_numeric)
                    sheet.write(row, 19, grand_total_transfer_total_out, category_format_numeric)
                    sheet.write(row, 20, grand_total_transfer_total_out_value, category_format_numeric)
                    
                    sheet.write(row, 21, grand_total_adjustment_total_in, category_format_numeric)
                    sheet.write(row, 22, grand_total_adjustment_total_in_value, category_format_numeric)
                    sheet.write(row, 23, grand_total_adjustment_total_out, category_format_numeric)
                    sheet.write(row, 24, grand_total_adjustment_total_out_value, category_format_numeric)
                    
                    sheet.write(row, 25, grand_total_closing, category_format_numeric)
                    sheet.write(row, 26, grand_unit_cost, category_format_numeric)
                    sheet.write(row, 27, grand_total_closing_valuation, category_format_numeric)
                else:
                    for summary in records:
                        if not data.show_zero_stock and not self.check_zero_moves(summary):
                            continue
                        sheet.write(row, 0, summary['product'], format_string)
                        sheet.write(row, 1, summary['product_uom'], format_string)
                        sheet.write(row, 2, summary['opening'], format_numeric)
                        sheet.write(row, 3, summary['avg_cost'], format_numeric)
                        sheet.write(row, 4, summary['opening_value'], format_numeric)
                        
                        sheet.write(row, 5, summary['purchase_total_in'], format_numeric)
                        sheet.write(row, 6, summary['purchase_total_in_value'], format_numeric)
                        sheet.write(row, 7, summary['purchase_total_out'], format_numeric)
                        sheet.write(row, 8, summary['purchase_total_out_value'], format_numeric)
                        
                        sheet.write(row, 9, summary['sale_total_out'], format_numeric)
                        sheet.write(row, 10, summary['sale_total_out_value'], format_numeric)
                        sheet.write(row, 11, summary['sales_total_in'], format_numeric)
                        sheet.write(row, 12, summary['sales_total_in_value'], format_numeric)                        
                        
                        sheet.write(row, 13, summary['transfer_total_in'], format_numeric)
                        sheet.write(row, 14, summary['transfer_total_in_value'], format_numeric)
                        sheet.write(row, 15, summary['transfer_total_out'], format_numeric)
                        sheet.write(row, 16, summary['transfer_total_out_value'], format_numeric)
                        
                        sheet.write(row, 17, summary['adjustment_total_in'], format_numeric)
                        sheet.write(row, 18, summary['adjustment_total_in_value'], format_numeric)
                        sheet.write(row, 19, summary['adjustment_total_out'], format_numeric)
                        sheet.write(row, 20, summary['adjustment_total_out_value'], format_numeric)
                        
                        sheet.write(row, 21, summary['closing'], format_numeric)
                        sheet.write(row, 22, summary['unit_cost'], format_numeric)
                        sheet.write(row, 23, summary['closing_value'], format_numeric)
                        sheet.write(row, 24, summary['barcode'], format_string)
                        
                        grand_total_opening = grand_total_opening + summary['opening']
                        grand_total_opening_value = grand_total_opening_value + summary['opening_value']
                        grand_total_sales_total_in = grand_total_sales_total_in + summary['sales_total_in']
                        grand_total_sales_total_in_value = grand_total_sales_total_in_value + summary['sales_total_in_value']
                        grand_total_sale_total_out = grand_total_sale_total_out + summary['sale_total_out']
                        grand_total_sale_total_out_value = grand_total_sale_total_out_value + summary['sale_total_out_value']
                        grand_total_purchase_total_in = grand_total_purchase_total_in + summary['purchase_total_in']
                        grand_total_purchase_total_in_value = grand_total_purchase_total_in_value + summary['purchase_total_in_value']
                        grand_total_purchase_total_out = grand_total_purchase_total_out + summary['purchase_total_out']
                        grand_total_purchase_total_out_value = grand_total_purchase_total_out_value + summary['purchase_total_out_value']
                        grand_total_transfer_total_in = grand_total_transfer_total_in + summary['transfer_total_in']
                        grand_total_transfer_total_out = grand_total_transfer_total_out + summary['transfer_total_out']
                        grand_total_transfer_total_in_value = grand_total_transfer_total_in_value + summary['transfer_total_in_value']
                        grand_total_transfer_total_out_value = grand_total_transfer_total_out_value + summary['transfer_total_out_value']
                        grand_total_adjustment_total_in = grand_total_adjustment_total_in + summary['adjustment_total_in']
                        grand_total_adjustment_total_in_value = grand_total_adjustment_total_in_value + summary['adjustment_total_in_value']
                        grand_total_adjustment_total_out = grand_total_adjustment_total_out + summary['adjustment_total_out']
                        grand_total_adjustment_total_out_value = grand_total_adjustment_total_out_value + summary['adjustment_total_out_value']
                        grand_total_closing = grand_total_closing + summary['closing']
                        grand_total_closing_valuation = grand_total_closing_valuation + summary['closing_value']
                        
                        row = row + 1
                        
                    # ****************************************[GRAND TOTAL]****************************
                    grand_avg_cost = grand_total_opening_value / grand_total_opening if grand_total_opening else 0.0
                    grand_unit_cost = grand_total_closing_valuation / grand_total_closing if grand_total_closing else 0.0
                    sheet.write(row, 0, "Grand Total", format_total_string)
                    sheet.write(row, 2, grand_total_opening, category_format_numeric)
                    sheet.write(row, 3, grand_avg_cost, category_format_numeric)
                    sheet.write(row, 4, grand_total_opening_value, category_format_numeric)
                    
                    sheet.write(row, 5, grand_total_purchase_total_in, category_format_numeric)
                    sheet.write(row, 6, grand_total_purchase_total_in_value, category_format_numeric)
                    sheet.write(row, 7, grand_total_purchase_total_out, category_format_numeric)
                    sheet.write(row, 8, grand_total_purchase_total_out_value, category_format_numeric)
                    
                    sheet.write(row, 9, grand_total_sale_total_out, category_format_numeric)
                    sheet.write(row, 10, grand_total_sale_total_out_value, category_format_numeric)
                    sheet.write(row, 11, grand_total_sales_total_in, category_format_numeric)
                    sheet.write(row, 12, grand_total_sales_total_in_value, category_format_numeric)
                    
                    sheet.write(row, 13, grand_total_transfer_total_in, category_format_numeric)
                    sheet.write(row, 14, grand_total_transfer_total_in_value, category_format_numeric)
                    sheet.write(row, 15, grand_total_transfer_total_out, category_format_numeric)
                    sheet.write(row, 16, grand_total_transfer_total_out_value, category_format_numeric)
                    
                    sheet.write(row, 17, grand_total_adjustment_total_in, category_format_numeric)
                    sheet.write(row, 18, grand_total_adjustment_total_in_value, category_format_numeric)
                    sheet.write(row, 19, grand_total_adjustment_total_out, category_format_numeric)
                    sheet.write(row, 20, grand_total_adjustment_total_out_value, category_format_numeric)
                    
                    sheet.write(row, 21, grand_total_closing, category_format_numeric)
                    sheet.write(row, 22, grand_unit_cost, category_format_numeric)
                    sheet.write(row, 23, grand_total_closing_valuation, category_format_numeric)


    def get_inQty(self,records,locations):
        total_in = 0
        for record in (records.filtered(lambda r: r.location_dest_id.id in locations.ids)):
            total_in += record.product_uom_id._compute_quantity(record.quantity, record.product_id.uom_id)
        return total_in
    
    def get_OutQty(self,records,locations):
        out = 0 
        for record in (records.filtered(lambda r: r.location_id.id in locations.ids)):
            out += record.product_uom_id._compute_quantity(record.quantity, record.product_id.uom_id)
        return out

    # Convert the date in Nepali Date Format and Returns in Start Date to End Date(Start Date in BS to End Date in BS)
    def date_converter(self, start, end):
        start_bs = nepali_datetime.date.from_datetime_date(
            fields.Date.from_string(start))
        end_bs = nepali_datetime.date.from_datetime_date(
            fields.Date.from_string(end))
        date = str(start) + " to " + str(end) + \
            " ( "+str(start_bs) + " to " + str(end_bs) + " )"
        return date
    
    def check_zero_moves(self, summary):
        if (summary['opening'] or summary['opening_value'] or summary['sales_total_in'] or summary['sale_total_out'] or summary['sales_total_in_value'] or summary['sale_total_out_value'] or 
            summary['purchase_total_in'] or summary['purchase_total_out'] or summary['purchase_total_in_value'] or summary['purchase_total_out_value'] or 
            summary['adjustment_total_in'] or summary['adjustment_total_out'] or summary['adjustment_total_in_value'] or summary['adjustment_total_out_value'] or summary['closing'] or summary['closing_value']):
            return True
        else:
            return False
        
        
    def print_category_wise(self, data, sheet, category_name_format, remark_format, format_string, format_numeric, format_total_string, category_format_numeric):        
        grand_total_opening = grand_total_sales_total_in = grand_total_sale_total_out = grand_total_purchase_total_in = grand_total_purchase_total_out = 0
        grand_total_closing= grand_total_transfer_total_in = grand_total_transfer_total_out = grand_total_adjustment_total_in = grand_total_adjustment_total_out = 0
        grand_total_closing_valuation = grand_total_opening_value = grand_total_sales_total_in_value = grand_total_sale_total_out_value = 0
        grand_total_purchase_total_in_value = grand_total_purchase_total_out_value = grand_total_adjustment_total_in_value = grand_total_adjustment_total_out_value = 0
        grand_total_transfer_total_in_value = grand_total_transfer_total_out_value = 0
        grand_total_mfd_total_in = grand_total_mfd_total_out = grand_total_mfd_total_value_in = grand_total_mfd_total_value_out = 0
        
        
        branches = data.company_id if data.company_id else self.env['res.company'].sudo().search([('parent_id','!=',False)])
        location_ids = data.location_ids if data.location_ids else self.env['stock.location'].sudo().search([('usage','=','internal'),('company_id','in', branches.ids)])


        row = category_row = 0
        if data.is_report_title:
            row = category_row = 8
        else:
            row = category_row = 2

        records, categories = self.get_records(data, location_ids, branches)
     
        if data.available_mrp:
            for category in categories:
                category_opening = category_sales_total_in = category_sale_total_out = category_purchase_total_in = category_purchase_total_out = 0
                category_closing= category_transfer_total_in = category_transfer_total_out = category_adjustment_total_in = category_adjustment_total_out = 0
                category_closing_valuation = category_opening_value = category_sales_total_in_value = category_sale_total_out_value = category_purchase_total_in_value = 0
                category_purchase_total_out_value = category_adjustment_total_in_value = category_adjustment_total_out_value = 0
                category_transfer_total_in_value = category_transfer_total_out_value = 0
                category_mfd_total_in = category_mfd_total_out = category_mfd_total_value_in = category_mfd_total_value_out = 0


                parent_categ = ' ('+category.parent_id.name+')' if category.parent_id else ""
                sheet.write(category_row, 0, category.name + parent_categ, category_name_format)
                row = category_row + 1

                categ_summary = [d for d in records if d['categ_id'] == category.id]
                
                if categ_summary:
                    for summary in categ_summary:
                        if not data.show_zero_stock and not self.check_zero_moves(summary):
                            continue
                        
                        sheet.write(row, 0, summary['product'], format_string)
                        sheet.write(row, 1, summary['product_uom'], format_string)
                        sheet.write(row, 2, summary['opening'], format_numeric)
                        sheet.write(row, 3, summary['avg_cost'], format_numeric)
                        sheet.write(row, 4, summary['opening_value'], format_numeric)
                        
                        sheet.write(row, 5, summary['purchase_total_in'], format_numeric)
                        sheet.write(row, 6, summary['purchase_total_in_value'], format_numeric)
                        sheet.write(row, 7, summary['purchase_total_out'], format_numeric)
                        sheet.write(row, 8, summary['purchase_total_out_value'], format_numeric)
                        
                        sheet.write(row, 9, summary['sale_total_out'], format_numeric)
                        sheet.write(row, 10, summary['sale_total_out_value'], format_numeric)
                        sheet.write(row, 11, summary['sales_total_in'], format_numeric)
                        sheet.write(row, 12, summary['sales_total_in_value'], format_numeric)
    
                        
                        sheet.write(row, 13, summary['mfd_total_in'], format_numeric)
                        sheet.write(row, 14, summary['mfd_total_in_value'], format_numeric)
                        sheet.write(row, 15, summary['mfd_total_out'], format_numeric)
                        sheet.write(row, 16, summary['mfd_total_out_value'], format_numeric)
                        
                        
                        sheet.write(row, 17, summary['transfer_total_in'], format_numeric)
                        sheet.write(row, 18, summary['transfer_total_in_value'], format_numeric)
                        sheet.write(row, 19, summary['transfer_total_out'], format_numeric)
                        sheet.write(row, 20, summary['transfer_total_out_value'], format_numeric)
                        
                        sheet.write(row, 21, summary['adjustment_total_in'], format_numeric)
                        sheet.write(row, 22, summary['adjustment_total_in_value'], format_numeric)
                        sheet.write(row, 23, summary['adjustment_total_out'], format_numeric)
                        sheet.write(row, 24, summary['adjustment_total_out_value'], format_numeric)
                        
                        sheet.write(row, 25, summary['closing'], format_numeric)
                        sheet.write(row, 26, summary['unit_cost'], format_numeric)
                        sheet.write(row, 27, summary['closing_value'], format_numeric)
                        sheet.write(row, 28, summary['barcode'], format_string)
                        row = row + 1
                        category_opening = category_opening + summary['opening']
                        category_opening_value = category_opening_value + summary['opening_value']
                        
                        category_purchase_total_in = category_purchase_total_in + summary['purchase_total_in']
                        category_purchase_total_in_value = category_purchase_total_in_value + summary['purchase_total_in_value']
                        category_purchase_total_out = category_purchase_total_out + summary['purchase_total_out']
                        category_purchase_total_out_value = category_purchase_total_out_value + summary['purchase_total_out_value']
                        
                        category_sales_total_in = category_sales_total_in + summary['sales_total_in']
                        category_sales_total_in_value = category_sales_total_in_value + summary['sales_total_in_value']
                        category_sale_total_out = category_sale_total_out + summary['sale_total_out']
                        category_sale_total_out_value = category_sale_total_out_value + summary['sale_total_out_value']
    
                        category_mfd_total_in = category_mfd_total_in + summary['mfd_total_in']
                        category_mfd_total_out = category_mfd_total_out + summary['mfd_total_out']
                        category_mfd_total_value_in = category_mfd_total_value_in + summary['mfd_total_in_value']
                        category_mfd_total_value_out = category_mfd_total_value_out + summary['mfd_total_out_value']
                        
                        category_transfer_total_in = category_transfer_total_in + summary['transfer_total_in']
                        category_transfer_total_out = category_transfer_total_out + summary['transfer_total_out']
                        category_transfer_total_in_value = category_transfer_total_in_value + summary['transfer_total_in_value']
                        category_transfer_total_out_value = category_transfer_total_out_value + summary['transfer_total_out_value']
                        
                        category_adjustment_total_in = category_adjustment_total_in + summary['adjustment_total_in']
                        category_adjustment_total_in_value = category_adjustment_total_in_value + summary['adjustment_total_in_value']
                        category_adjustment_total_out = category_adjustment_total_out + summary['adjustment_total_out']
                        category_adjustment_total_out_value = category_adjustment_total_out_value + summary['adjustment_total_out_value']
                    
                        category_closing = category_closing + summary['closing']
                        category_closing_valuation = category_closing_valuation + summary['closing_value']
                    
                # ============================ [Category Total] ==========================
                category_avg_cost = category_opening_value / category_opening if category_opening else 0.0
                category_unit_cost = category_closing_valuation / category_closing if category_closing else 0.0
                
                
                sheet.write(category_row, 2, category_opening, category_format_numeric)
                sheet.write(category_row, 3, category_avg_cost, category_format_numeric)
                sheet.write(category_row, 4, category_opening_value, category_format_numeric)
                
         
                sheet.write(category_row, 5, category_purchase_total_in, category_format_numeric)
                sheet.write(category_row, 6, category_purchase_total_in_value, category_format_numeric)
                sheet.write(category_row, 7, category_purchase_total_out, category_format_numeric)
                sheet.write(category_row, 8, category_purchase_total_out_value, category_format_numeric)

                
                sheet.write(category_row, 9, category_sale_total_out, category_format_numeric)
                sheet.write(category_row, 10, category_sale_total_out_value, category_format_numeric)
                sheet.write(category_row, 11, category_sales_total_in, category_format_numeric)
                sheet.write(category_row, 12, category_sales_total_in_value, category_format_numeric)

                sheet.write(category_row, 13, category_mfd_total_in, category_format_numeric)
                sheet.write(category_row, 14, category_mfd_total_value_in, category_format_numeric)
                sheet.write(category_row, 15, category_mfd_total_out, category_format_numeric)
                sheet.write(category_row, 16, category_mfd_total_value_out, category_format_numeric)
                
                sheet.write(category_row, 17, category_transfer_total_in, category_format_numeric)
                sheet.write(category_row, 18, category_transfer_total_in_value, category_format_numeric)
                sheet.write(category_row, 19, category_transfer_total_out, category_format_numeric)
                sheet.write(category_row, 20, category_transfer_total_out_value, category_format_numeric)
                
                sheet.write(category_row, 21, category_adjustment_total_in, category_format_numeric)
                sheet.write(category_row, 22, category_adjustment_total_in_value, category_format_numeric)
                sheet.write(category_row, 23, category_adjustment_total_out, category_format_numeric)
                sheet.write(category_row, 24, category_adjustment_total_out_value, category_format_numeric)
                
                sheet.write(category_row, 25, category_closing, category_format_numeric)
                sheet.write(category_row, 26, category_unit_cost, category_format_numeric)
                sheet.write(category_row, 27, category_closing_valuation, category_format_numeric)
                
                # ============================= [Grand Total] ===========================
                category_row = row
                grand_total_opening = grand_total_opening + category_opening
                grand_total_opening_value = grand_total_opening_value + category_opening_value
                grand_total_sales_total_in = grand_total_sales_total_in + category_sales_total_in
                grand_total_sales_total_in_value = grand_total_sales_total_in_value + category_sales_total_in_value
                grand_total_sale_total_out = grand_total_sale_total_out + category_sale_total_out
                grand_total_sale_total_out_value = grand_total_sale_total_out_value + category_sale_total_out_value
                grand_total_purchase_total_in = grand_total_purchase_total_in + category_purchase_total_in
                grand_total_purchase_total_in_value = grand_total_purchase_total_in_value + category_purchase_total_in_value
                grand_total_purchase_total_out = grand_total_purchase_total_out + category_purchase_total_out
                grand_total_purchase_total_out_value = grand_total_purchase_total_out_value + category_purchase_total_out_value
                grand_total_transfer_total_in = grand_total_transfer_total_in + category_transfer_total_in
                grand_total_transfer_total_out = grand_total_transfer_total_out + category_transfer_total_out
                grand_total_transfer_total_in_value = grand_total_transfer_total_in_value + category_transfer_total_in_value
                grand_total_transfer_total_out_value = grand_total_transfer_total_out_value + category_transfer_total_out_value
                
                grand_total_mfd_total_in = grand_total_mfd_total_in + category_mfd_total_in
                grand_total_mfd_total_out = grand_total_mfd_total_out + category_mfd_total_out
                grand_total_mfd_total_value_in = grand_total_mfd_total_value_in + category_mfd_total_value_in
                grand_total_mfd_total_value_out = grand_total_mfd_total_value_out + category_mfd_total_value_out
                
                grand_total_adjustment_total_in = grand_total_adjustment_total_in + category_adjustment_total_in
                grand_total_adjustment_total_in_value = grand_total_adjustment_total_in_value + category_adjustment_total_in_value
                grand_total_adjustment_total_out = grand_total_adjustment_total_out + category_adjustment_total_out
                grand_total_adjustment_total_out_value = grand_total_adjustment_total_out_value + category_adjustment_total_out_value
                grand_total_closing = grand_total_closing + category_closing
                grand_total_closing_valuation = grand_total_closing_valuation + category_closing_valuation

            # ****************************************[GRAND TOTAL]****************************
                grand_avg_cost = grand_total_opening_value / grand_total_opening if grand_total_opening else 0.0
                grand_unit_cost = grand_total_closing_valuation / grand_total_closing if grand_total_closing else 0.0
                sheet.write(row, 0, "Grand Total", format_total_string)
                sheet.write(row, 2, grand_total_opening, category_format_numeric)
                sheet.write(row, 3, grand_avg_cost, category_format_numeric)
                sheet.write(row, 4, grand_total_opening_value, category_format_numeric)
                
                
                sheet.write(row, 5, grand_total_purchase_total_in, category_format_numeric)
                sheet.write(row, 6, grand_total_purchase_total_in_value, category_format_numeric)
                sheet.write(row, 7, grand_total_purchase_total_out, category_format_numeric)
                sheet.write(row, 8, grand_total_purchase_total_out_value, category_format_numeric)
                
                
                sheet.write(row, 9, grand_total_sale_total_out, category_format_numeric)
                sheet.write(row, 10, grand_total_sale_total_out_value, category_format_numeric)
                sheet.write(row, 11, grand_total_sales_total_in, category_format_numeric)
                sheet.write(row, 12, grand_total_sales_total_in_value, category_format_numeric)

                sheet.write(row, 13, grand_total_mfd_total_in, category_format_numeric)
                sheet.write(row, 14, grand_total_mfd_total_value_in, category_format_numeric)
                sheet.write(row, 15, grand_total_mfd_total_out, category_format_numeric)
                sheet.write(row, 16, grand_total_mfd_total_value_out, category_format_numeric)
                
                sheet.write(row, 17, grand_total_transfer_total_in, category_format_numeric)
                sheet.write(row, 18, grand_total_transfer_total_in_value, category_format_numeric)
                sheet.write(row, 19, grand_total_transfer_total_out, category_format_numeric)
                sheet.write(row, 20, grand_total_transfer_total_out_value, category_format_numeric)
                
                sheet.write(row, 21, grand_total_adjustment_total_in, category_format_numeric)
                sheet.write(row, 22, grand_total_adjustment_total_in_value, category_format_numeric)
                sheet.write(row, 23, grand_total_adjustment_total_out, category_format_numeric)
                sheet.write(row, 24, grand_total_adjustment_total_out_value, category_format_numeric)
                
                sheet.write(row, 25, grand_total_closing, category_format_numeric)
                sheet.write(row, 26, grand_unit_cost, category_format_numeric)
                sheet.write(row, 27, grand_total_closing_valuation, category_format_numeric)
        else:
            for category in categories:
                category_opening = category_sales_total_in = category_sale_total_out = category_purchase_total_in = category_purchase_total_out = 0
                category_closing= category_transfer_total_in = category_transfer_total_out = category_adjustment_total_in = category_adjustment_total_out = 0
                category_closing_valuation = category_opening_value = category_sales_total_in_value = category_sale_total_out_value = category_purchase_total_in_value = 0
                category_purchase_total_out_value = category_adjustment_total_in_value = category_adjustment_total_out_value = 0
                category_transfer_total_in_value = category_transfer_total_out_value = 0


                parent_categ = ' ('+category.parent_id.name+')' if category.parent_id else ""
                sheet.write(category_row, 0, category.name + parent_categ, category_name_format)
                row = category_row + 1

                categ_summary = [d for d in records if d['categ_id'] == category.id]
                
                if categ_summary:
                    for summary in categ_summary:
                        if not data.show_zero_stock and not self.check_zero_moves(summary):
                            continue
                        
                        sheet.write(row, 0, summary['product'], format_string)
                        sheet.write(row, 1, summary['product_uom'], format_string)
                        sheet.write(row, 2, summary['opening'], format_numeric)
                        sheet.write(row, 3, summary['avg_cost'], format_numeric)
                        sheet.write(row, 4, summary['opening_value'], format_numeric)
                        
                        sheet.write(row, 5, summary['purchase_total_in'], format_numeric)
                        sheet.write(row, 6, summary['purchase_total_in_value'], format_numeric)
                        sheet.write(row, 7, summary['purchase_total_out'], format_numeric)
                        sheet.write(row, 8, summary['purchase_total_out_value'], format_numeric)
                        
                        sheet.write(row, 9, summary['sale_total_out'], format_numeric)
                        sheet.write(row, 10, summary['sale_total_out_value'], format_numeric)
                        sheet.write(row, 11, summary['sales_total_in'], format_numeric)
                        sheet.write(row, 12, summary['sales_total_in_value'], format_numeric)
    
                        sheet.write(row, 13, summary['transfer_total_in'], format_numeric)
                        sheet.write(row, 14, summary['transfer_total_in_value'], format_numeric)
                        sheet.write(row, 15, summary['transfer_total_out'], format_numeric)
                        sheet.write(row, 16, summary['transfer_total_out_value'], format_numeric)
                        
                        sheet.write(row, 17, summary['adjustment_total_in'], format_numeric)
                        sheet.write(row, 18, summary['adjustment_total_in_value'], format_numeric)
                        sheet.write(row, 19, summary['adjustment_total_out'], format_numeric)
                        sheet.write(row, 20, summary['adjustment_total_out_value'], format_numeric)
                        
                        sheet.write(row, 21, summary['closing'], format_numeric)
                        sheet.write(row, 22, summary['unit_cost'], format_numeric)
                        sheet.write(row, 23, summary['closing_value'], format_numeric)
                        sheet.write(row, 24, summary['barcode'], format_string)
                        row = row + 1
                        category_opening = category_opening + summary['opening']
                        category_opening_value = category_opening_value + summary['opening_value']
                        
                        category_purchase_total_in = category_purchase_total_in + summary['purchase_total_in']
                        category_purchase_total_in_value = category_purchase_total_in_value + summary['purchase_total_in_value']
                        category_purchase_total_out = category_purchase_total_out + summary['purchase_total_out']
                        category_purchase_total_out_value = category_purchase_total_out_value + summary['purchase_total_out_value']
                        
                        category_sales_total_in = category_sales_total_in + summary['sales_total_in']
                        category_sales_total_in_value = category_sales_total_in_value + summary['sales_total_in_value']
                        category_sale_total_out = category_sale_total_out + summary['sale_total_out']
                        category_sale_total_out_value = category_sale_total_out_value + summary['sale_total_out_value']
                            
                        category_transfer_total_in = category_transfer_total_in + summary['transfer_total_in']
                        category_transfer_total_out = category_transfer_total_out + summary['transfer_total_out']
                        category_transfer_total_in_value = category_transfer_total_in_value + summary['transfer_total_in_value']
                        category_transfer_total_out_value = category_transfer_total_out_value + summary['transfer_total_out_value']
                        
                        category_adjustment_total_in = category_adjustment_total_in + summary['adjustment_total_in']
                        category_adjustment_total_in_value = category_adjustment_total_in_value + summary['adjustment_total_in_value']
                        category_adjustment_total_out = category_adjustment_total_out + summary['adjustment_total_out']
                        category_adjustment_total_out_value = category_adjustment_total_out_value + summary['adjustment_total_out_value']
                    
                        category_closing = category_closing + summary['closing']
                        category_closing_valuation = category_closing_valuation + summary['closing_value']
                    
                # ============================ [Category Total] ==========================
                category_avg_cost = category_opening_value / category_opening if category_opening else 0.0
                category_unit_cost = category_closing_valuation / category_closing if category_closing else 0.0
                
                
                sheet.write(category_row, 2, category_opening, category_format_numeric)
                sheet.write(category_row, 3, category_avg_cost, category_format_numeric)
                sheet.write(category_row, 4, category_opening_value, category_format_numeric)
                
                sheet.write(category_row, 5, category_purchase_total_in, category_format_numeric)
                sheet.write(category_row, 6, category_purchase_total_in_value, category_format_numeric)
                sheet.write(category_row, 7, category_purchase_total_out, category_format_numeric)
                sheet.write(category_row, 8, category_purchase_total_out_value, category_format_numeric)
                
                sheet.write(category_row, 9, category_sale_total_out, category_format_numeric)
                sheet.write(category_row, 10, category_sale_total_out_value, category_format_numeric)
                sheet.write(category_row, 11, category_sales_total_in, category_format_numeric)
                sheet.write(category_row, 12, category_sales_total_in_value, category_format_numeric)
                
                sheet.write(category_row, 13, category_transfer_total_in, category_format_numeric)
                sheet.write(category_row, 14, category_transfer_total_in_value, category_format_numeric)
                sheet.write(category_row, 15, category_transfer_total_out, category_format_numeric)
                sheet.write(category_row, 16, category_transfer_total_out_value, category_format_numeric)
                
                sheet.write(category_row, 17, category_adjustment_total_in, category_format_numeric)
                sheet.write(category_row, 18, category_adjustment_total_in_value, category_format_numeric)
                sheet.write(category_row, 19, category_adjustment_total_out, category_format_numeric)
                sheet.write(category_row, 20, category_adjustment_total_out_value, category_format_numeric)
                
                sheet.write(category_row, 21, category_closing, category_format_numeric)
                sheet.write(category_row, 22, category_unit_cost, category_format_numeric)
                sheet.write(category_row, 23, category_closing_valuation, category_format_numeric)
                
                # ============================= [Grand Total] ===========================
                category_row = row
                grand_total_opening = grand_total_opening + category_opening
                grand_total_opening_value = grand_total_opening_value + category_opening_value
                grand_total_sales_total_in = grand_total_sales_total_in + category_sales_total_in
                grand_total_sales_total_in_value = grand_total_sales_total_in_value + category_sales_total_in_value
                grand_total_sale_total_out = grand_total_sale_total_out + category_sale_total_out
                grand_total_sale_total_out_value = grand_total_sale_total_out_value + category_sale_total_out_value
                grand_total_purchase_total_in = grand_total_purchase_total_in + category_purchase_total_in
                grand_total_purchase_total_in_value = grand_total_purchase_total_in_value + category_purchase_total_in_value
                grand_total_purchase_total_out = grand_total_purchase_total_out + category_purchase_total_out
                grand_total_purchase_total_out_value = grand_total_purchase_total_out_value + category_purchase_total_out_value
                grand_total_transfer_total_in = grand_total_transfer_total_in + category_transfer_total_in
                grand_total_transfer_total_out = grand_total_transfer_total_out + category_transfer_total_out
                grand_total_transfer_total_in_value = grand_total_transfer_total_in_value + category_transfer_total_in_value
                grand_total_transfer_total_out_value = grand_total_transfer_total_out_value + category_transfer_total_out_value                
                grand_total_adjustment_total_in = grand_total_adjustment_total_in + category_adjustment_total_in
                grand_total_adjustment_total_in_value = grand_total_adjustment_total_in_value + category_adjustment_total_in_value
                grand_total_adjustment_total_out = grand_total_adjustment_total_out + category_adjustment_total_out
                grand_total_adjustment_total_out_value = grand_total_adjustment_total_out_value + category_adjustment_total_out_value
                grand_total_closing = grand_total_closing + category_closing
                grand_total_closing_valuation = grand_total_closing_valuation + category_closing_valuation

            # ****************************************[GRAND TOTAL]****************************
                grand_avg_cost = grand_total_opening_value / grand_total_opening if grand_total_opening else 0.0
                grand_unit_cost = grand_total_closing_valuation / grand_total_closing if grand_total_closing else 0.0
                sheet.write(row, 0, "Grand Total", format_total_string)
                sheet.write(row, 2, grand_total_opening, category_format_numeric)
                sheet.write(row, 3, grand_avg_cost, category_format_numeric)
                sheet.write(row, 4, grand_total_opening_value, category_format_numeric)
                
                sheet.write(row, 5, grand_total_purchase_total_in, category_format_numeric)
                sheet.write(row, 6, grand_total_purchase_total_in_value, category_format_numeric)
                sheet.write(row, 7, grand_total_purchase_total_out, category_format_numeric)
                sheet.write(row, 8, grand_total_purchase_total_out_value, category_format_numeric)
                
                
                sheet.write(row, 9, grand_total_sale_total_out, category_format_numeric)
                sheet.write(row, 10, grand_total_sale_total_out_value, category_format_numeric)
                sheet.write(row, 11, grand_total_sales_total_in, category_format_numeric)
                sheet.write(row, 12, grand_total_sales_total_in_value, category_format_numeric)

                sheet.write(row, 13, grand_total_transfer_total_in, category_format_numeric)
                sheet.write(row, 14, grand_total_transfer_total_in_value, category_format_numeric)
                sheet.write(row, 15, grand_total_transfer_total_out, category_format_numeric)
                sheet.write(row, 16, grand_total_transfer_total_out_value, category_format_numeric)
                
                sheet.write(row, 17, grand_total_adjustment_total_in, category_format_numeric)
                sheet.write(row, 18, grand_total_adjustment_total_in_value, category_format_numeric)
                sheet.write(row, 19, grand_total_adjustment_total_out, category_format_numeric)
                sheet.write(row, 20, grand_total_adjustment_total_out_value, category_format_numeric)
                
                sheet.write(row, 21, grand_total_closing, category_format_numeric)
                sheet.write(row, 22, grand_unit_cost, category_format_numeric)
                sheet.write(row, 23, grand_total_closing_valuation, category_format_numeric)
                
            
            