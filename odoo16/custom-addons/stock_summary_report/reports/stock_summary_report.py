# -*- coding: utf-8 -*-

from odoo import models, fields, _
import datetime
from datetime import datetime, timedelta, date
import dateutil.parser
import pytz
import nepali_datetime


class StockSummaryReportXls(models.AbstractModel):
    _name = 'report.stock_summary_report.stock_summary_report.xlsx'
    _inherit = 'report.report_xlsx.abstract'

    def generate_xlsx_report(self, workbook, data, lines):
        sheet = workbook.add_worksheet('Stock Summary')

        self.print_header(data, workbook, sheet)
        self.get_product_with_category(data, workbook, sheet)

    def print_header(self, data, workbook, sheet):
        format_header = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'center', 'bold': True, 'bg_color': 'silver', 'border': True})
        format_header_no_bg = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'center', 'bold': True, 'border': True})
        format_header_title = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 12, 'align': 'center', 'bold': True, 'border': True})
        company = self.env['res.company'].search(
            [('id', '=', data['form']['company_id'])])
        address = company.partner_id.contact_address
        user = self.env.user.name
        tz = pytz.timezone(self.env.user.tz) if self.env.user.tz else pytz.timezone(
            "Asia/Kathmandu")
        time = pytz.utc.localize(datetime.now()).astimezone(tz)
        sheet.merge_range('A1:Q1', 'Generated On : ' + str(time.strftime(
            "%d/%m/%Y, %I:%M:%S %p")) + "\t \t \t By:  " + str(user), format_header_no_bg)
        sheet.merge_range('A2:Q2', company.name, format_header_title)
        sheet.merge_range('A3:Q3 ', address, format_header_no_bg)

        sheet.merge_range('A4:Q4', 'Location: ' +
                          str(data['location']), format_header_no_bg)

        sheet.merge_range('A5:Q5', 'Stock Summary', format_header_title)
        date = self.date_converter(
            data['form']['start_date'], data['form']['end_date'])

        sheet.merge_range('A6:Q6', 'Date: ' + date, format_header_no_bg)
        sheet.merge_range('C7:E7', 'Opening Balance', format_header)
        sheet.merge_range('F7:H7', 'Inwards', format_header)
        sheet.merge_range('I7:K7', 'Outwards', format_header)
        sheet.merge_range('L7:N7', 'Closing Balance', format_header)
        sheet.merge_range('A7:A8', 'Particulars', format_header)
        sheet.merge_range('B7:B8', 'UOM', format_header)
        sheet.merge_range('O7:P7', 'Adjustment Qty', format_header)
        sheet.merge_range('Q7:Q8', 'Remarks', format_header)
        sheet.write(7, 2, 'Quantity', format_header)
        sheet.write(7, 3, 'Rate', format_header)
        sheet.write(7, 4, 'Value', format_header)
        sheet.write(7, 5, 'Quantity', format_header)
        sheet.write(7, 6, 'Rate', format_header)
        sheet.write(7, 7, 'Value', format_header)
        sheet.write(7, 8, 'Quantity', format_header)
        sheet.write(7, 9, 'Rate', format_header)
        sheet.write(7, 10, 'Value', format_header)
        sheet.write(7, 11, 'Quantity', format_header)
        sheet.write(7, 12, 'Rate', format_header)
        sheet.write(7, 13, 'Value', format_header)
        sheet.write(7, 14, 'IN', format_header)
        sheet.write(7, 15, 'OUT', format_header)

        sheet.set_column('A7:A7',30)
        sheet.set_column('Q7:Q7',15)


    def get_records(self, data, location=None, product_id=None):
        '''
        @param start_date: start date
        @param end_date: end date
        @param location_id: location ID
        @param product_id: Product IDs
        @returns: recordset
        '''
        domains = []
        general_domains = []
        general_domains += [
            ('state', '=', 'done'),
            ('product_id.id', '=', product_id),
            '|',
            ('location_id.id', '=', location),
            ('location_dest_id.id', '=', location)
        ]
        domains += [
            ('date', '>=', data['form']['start_date']),
            ('date', '<=', data['form']['end_date']),
            ('state', '=', 'done'),
            ('product_id.id', '=', product_id),
            '|',
            ('location_id.id', '=', location),
            ('location_dest_id.id', '=', location)
        ]
        records = self.env['stock.move'].search(domains, order='date asc')
        general_rec = self.env['stock.move.line'].search(general_domains, order='date asc')
        product_id = self.env['product.product'].search(
            [('id', '=', product_id), ('type', '=', 'product')])
        location_name = self.env['stock.location'].search(
            [('id', '=', location)]).display_name
        # opening_date = datetime.strptime(
        #     data['form']['start_date'], "%Y-%m-%d").date() + timedelta(days=-1)
        opening_date = datetime.strptime(
            data['form']['start_date'], "%Y-%m-%d").date()
        closing_date = datetime.strptime(
            data['form']['end_date'], "%Y-%m-%d").date()
        
        opening_record = general_rec.filtered(lambda r: r.date.date() < opening_date)

        opening = self.get_inQty(opening_record,location) - self.get_OutQty(opening_record,location)
        # opening = product_id.with_context(
        #     {'to_date': str(opening_date), 'location': location}).qty_available
        # opening_value = product_id.with_context({'to_date': str(opening_date),'location': location}).stock_value
        opening_value = opening * (product_id.standard_price)
        closing = product_id.with_context(
            {'to_date': str(closing_date), 'location': location}).qty_available
        # closing_value = product_id.with_context({'to_date': str(closing_date),'location': location}).stock_value
        closing_value = closing * (product_id.standard_price)
        total_in = 0
        # total_in_value =0
        for record in (records.filtered(lambda r: r.location_dest_id.id == location)):
            total_in += record.product_uom._compute_quantity(
                record.quantity_done, record.product_id.uom_id)
            # total_in_value += record.value
        total_out = 0
        # total_out_value = 0
        for record in (records.filtered(lambda r: r.location_id.id == location)):
            total_out += record.product_uom._compute_quantity(
                record.quantity_done, record.product_id.uom_id)
            # total_out_value += abs(record.value)
        adj_in_qty = 0.0
        adj_out_qty = 0.0
        adj_stats = ""
        for record in (records.filtered(lambda r: r.location_id.usage == 'inventory')):
            adj_in_qty += record.product_uom._compute_quantity(record.quantity_done, record.product_id.uom_id)
        for record in (records.filtered(lambda r:r.location_dest_id.usage == 'inventory')):
            adj_out_qty += record.product_uom._compute_quantity(record.quantity_done, record.product_id.uom_id)

        if adj_in_qty != 0.0 and adj_out_qty != 0.0:
            adj_stats = "Adjustment In & Out"
        elif adj_in_qty != 0.0:
            adj_stats = "Adjustment In"
        elif adj_out_qty != 0.0:
            adj_stats = "Adjustment Out"
        else:
            adj_stats = ""

        summary = {
            'product': product_id,
            'product_name': product_id.name,
            'product_uom': product_id.uom_id.name,
            'opening': opening,
            'opening_value': opening * (product_id.standard_price),
            'opening_rate': self.test_division_by_zero(opening_value,opening),
            'closing': closing,
            'closing_value': closing * (product_id.standard_price),
            'closing_rate': self.test_division_by_zero(closing_value,closing),
            'total_in': total_in,
            'total_in_rate': self.test_division_by_zero(total_in * (product_id.standard_price),total_in),
            # 'total_in_rate': product_id.standard_price,
            'total_in_value': total_in * (product_id.standard_price),
            'total_out': total_out,
            'total_out_value': total_out * (product_id.standard_price),
            'total_out_rate': self.test_division_by_zero(total_out * (product_id.standard_price),total_out),
            'adj_in' : adj_in_qty,
            'adj_out':  adj_out_qty,
            'remarks': adj_stats
        }
        return summary

    def get_product_with_category(self, data, workbook, sheet):
        # format of Cells according to data type and categories
        format_total_string = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'center', 'bold': True, 'bg_color': 'silver', 'border': True})
        format_string = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'left', 'bold': False, 'border': True})
        format_numeric = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'num_format': '#,##0.00', 'bold': False, 'border': True})

        category_name_format = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'left', 'bold': True, 'bg_color': 'silver', 'border': True})
        remark_format = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'center', 'bold': True, 'bg_color': 'silver', 'border': True})
        category_format_numeric = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'num_format': '#,##0.00', 'bold': True, 'bg_color': 'silver', 'border': True})
        #
        location = data['form']['location_id']
        products = self.env['product.product'].search(
            [('type', '=', 'product')])
        # categories = list(set([product.categ_id.id for product in products]))
        parent_category = data['form']['product_category']
        categ_records = self.env['product.category'].search(
            ['|', ('parent_id', '=', parent_category), ('id', '=', parent_category)])
        row = category_row = 8
        total_opening = total_in = total_out = total_closing = 0

        for category in categ_records:
            category_opening = category_in = category_out = category_closing = 0
            sheet.write(category_row, 0, category.name, category_name_format)
            row = category_row + 1
            cate_products = self.env['product.product'].search(
                [('categ_id.id', '=', category.id), ('type', '=', 'product')])
            for product in cate_products:
                summary = self.get_records(
                    data, location=data['form']['location_id'], product_id=product.id)
                sheet.write(row, 0, summary['product_name'], format_string)
                sheet.write(row, 1, summary['product_uom'], format_string)
                sheet.write(row, 2, summary['opening'], format_numeric)
                sheet.write(row, 3, summary['opening_rate'], format_numeric)
                sheet.write(row, 4, summary['opening_value'], format_numeric)
                sheet.write(row, 5, summary['total_in'], format_numeric)
                sheet.write(row, 6, summary['total_in_rate'], format_numeric)
                sheet.write(row, 7, summary['total_in_value'], format_numeric)
                sheet.write(row, 8, summary['total_out'], format_numeric)
                sheet.write(row, 9, summary['total_out_rate'], format_numeric)
                sheet.write(
                    row, 10, summary['total_out_value'], format_numeric)
                sheet.write(row, 11, summary['closing'], format_numeric)
                sheet.write(row, 12, summary['closing_rate'], format_numeric)
                sheet.write(row, 13, summary['closing_value'], format_numeric)
                sheet.write(row, 14, summary['adj_in'], format_numeric)
                sheet.write(row, 15, summary['adj_out'], format_numeric)
                sheet.write(row, 16, summary['remarks'], remark_format)
                row = row + 1
                category_opening = category_opening + summary['opening_value']
                category_in = category_in + summary['total_in_value']
                category_out = category_out + summary['total_out_value']
                category_closing = category_closing + summary['closing_value']
            sheet.write(category_row, 4, category_opening,
                        category_format_numeric)
            sheet.write(category_row, 7, category_in, category_format_numeric)
            sheet.write(category_row, 10, category_out,
                        category_format_numeric)
            sheet.write(category_row, 13, category_closing,
                        category_format_numeric)
            category_row = row + 1
            total_opening = total_opening + category_opening
            total_in = total_in + category_in
            total_out = total_out + category_out
            total_closing = total_closing + category_closing

        sheet.write(category_row, 0, "Grand Total", format_total_string)
        sheet.write(category_row, 4, total_opening, category_format_numeric)
        sheet.write(category_row, 7, total_in, category_format_numeric)
        sheet.write(category_row, 10, total_out, category_format_numeric)
        sheet.write(category_row, 13, total_closing, category_format_numeric)

    def test_division_by_zero(self,x, y):
        return 0 if y == 0 else x / y

    def get_inQty(self,records,location):
        total_in = 0
        for record in (records.filtered(lambda r: r.location_dest_id.id == location)):
            total_in += record.product_uom_id._compute_quantity(record.qty_done, record.product_id.uom_id)
        return total_in
    
    def get_OutQty(self,records,location):
        out = 0 
        for record in (records.filtered(lambda r: r.location_id.id == location)):
            out += record.product_uom_id._compute_quantity(record.qty_done, record.product_id.uom_id)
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
