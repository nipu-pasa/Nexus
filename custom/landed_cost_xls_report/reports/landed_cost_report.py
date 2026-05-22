# -*- coding: utf-8 -*-

from odoo import models, fields, _
import datetime
from datetime import datetime
import pytz


class LandedCostReport(models.AbstractModel):
    _name = 'report.landed_cost_xls_report.landed_cost_report.xlsx'
    _inherit = 'report.report_xlsx.abstract'
    _description = 'Landed Cost Excel Report'


    def generate_xlsx_report(self, workbook, data, lines):
        sheet = workbook.add_worksheet('Landed Cost')
        sheet.set_zoom(75)
        sheet.set_print_scale(50)
        wizard_data = self.env['stock.landed.cost.wizard'].browse(data['wizard_id'])
        landed_cost_template = self.env['product.product'].search([('landed_cost_ok', '=', True)], order='id asc')
        self.print_header(wizard_data, workbook, sheet,  landed_cost_template)
        self.get_product_with_category(wizard_data, workbook, sheet, landed_cost_template)

    def print_header(self, data, workbook, sheet, landed_cost_template):
        format_header_no_bg = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'center', 'valign': 'center', 'bold': True, 'border': True})
        format_header_title = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 12, 'align': 'center', 'bold': True, 'border': True})

        landed_cost_title_only = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 11, 'border_color':'white', 'font_color': 'white', 'align': 'center', 'bold': True, 'valign': 'vcenter', 'bg_color': '#611729', 'text_wrap': True,  'border': True})

        landed_cost_heading = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 11, 'border_color':'white', 'font_color': 'white', 'align': 'center', 'bold': True, 'valign': 'vcenter', 'bg_color': '#be480a', 'text_wrap': True,  'border': True})
        
        non_landed_cost_heading = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 11, 'border_color':'white', 'font_color': 'white', 'align': 'center', 'bold': True, 'valign': 'vcenter', 'bg_color': '#224b12', 'text_wrap': True,  'border': True})
        

        heading_line_third = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'center', 'bold': True, 'valign': 'vcenter', 'bg_color': 'silver', 'text_wrap': True,  'border': True})
        
        address = data.company_id.partner_id.contact_address
        user = self.env.user.name
        landed_cost_template = landed_cost_template
        lenght_of_landed_cost = 0
        lenght_of_landed_cost += len(landed_cost_template)
        tz = pytz.timezone(self.env.user.tz) if self.env.user.tz else pytz.timezone("Asia/Kathmandu")
        time = pytz.utc.localize(datetime.now()).astimezone(tz)

        # Column Header
        row = 4
        col = 0
        sheet.merge_range(row, col,row+1, col, 'Product Category', non_landed_cost_heading)
        sheet.merge_range(row, col+1,row+1, col+1, 'Product Name', non_landed_cost_heading)
        sheet.merge_range(row, col+2,row+1, col+2, 'Supplier Name', non_landed_cost_heading)
        sheet.merge_range(row, col+3,row+1, col+4, 'Material Cost', non_landed_cost_heading)
        sheet.merge_range(row, col+5,row, 4+lenght_of_landed_cost*2+2, 'Landed Cost', landed_cost_title_only)
        sheet.merge_range(row+2, col,row+2, col+2, '', format_header_no_bg)
        sheet.write(row+2, col+3, 'Per Unit', heading_line_third)
        sheet.write(row+2, col+4, 'Total Value', heading_line_third)
        col = 5
        for cost_name in landed_cost_template:
            sheet.merge_range(row+1, col, row+1, col+1, cost_name.name, landed_cost_heading)
            sheet.write(row+2, col, 'Per Unit', heading_line_third)
            sheet.write(row+2, col+1, 'Total Value', heading_line_third)
            col += 2
        
        sheet.merge_range(row+1, col, row+1, col+1, 'Total Landed Cost', landed_cost_heading)
        sheet.write(row+2, col, 'Per Unit', heading_line_third)
        sheet.write(row+2, col+1, 'Total Value', heading_line_third)

        sheet.merge_range(row, col+2,row+1, col+4, '', format_header_no_bg)
        # sheet.merge_range(row, col+4,row+1, col+4, '', format_header_no_bg)
        sheet.write(row+2, col+2, 'Per Unit Cost', heading_line_third)
        sheet.write(row+2, col+3, 'Total Cost', heading_line_third)
        sheet.write(row+2, col+4, 'Sales Price Per Unit', heading_line_third)
        sheet.set_column(col+4,col+4, 10)

        # Title And Header
        sheet.merge_range(0, 0, 0, col+4, 'Generated On : ' + str(time.strftime(
            "%d/%m/%Y, %I:%M:%S %p")) + "\t \t \t By:  " + str(user), format_header_no_bg)
        sheet.merge_range(1, 0, 1, col+4, data.company_id.name, format_header_title)
        sheet.merge_range(2, 0, 2, col+4, address, format_header_no_bg)
        sheet.merge_range(3, 0, 3, col+4, 'Landed Cost Report', format_header_title)
        sheet.set_column('A6:A6',15)
        sheet.set_column('B6:B6',20)
        sheet.set_column('C6:C6',20)
        sheet.set_row(2,45)
        sheet.set_row(5,40)
        sheet.set_row(6,30)

    def get_records(self, data, landed_cost_template, locations=None, product_id=None):
        lst = []
        domains = []
        domains += [
            ('date', '>=', data.fiscal_year.date_from),
            ('date', '<=', data.fiscal_year.date_to),
            ('state', '=', 'done'),
            ('product_id.id', '=', product_id.id),
            ('location_dest_id.id', 'in', locations.ids),
            ('location_id.usage', '=','supplier'),
        ]
        purchase_rec_in = self.env['stock.move'].search(domains, order='date asc')
        for move in purchase_rec_in:
            valuations = move.stock_valuation_layer_ids
            # total_cost_value = sum(valuations.mapped('value'))
            valuation_line = valuations.filtered(lambda r: r.stock_landed_cost_id.id == False)
            total_value_without_landed = sum(valuation_line.mapped('value'))
            total_qty_without_landed = sum(valuation_line.mapped('quantity'))
            per_unit_without_landed = total_value_without_landed / total_qty_without_landed if total_qty_without_landed else 0.0
            # total_cost_per_unit = total_cost_value / total_qty_without_landed if total_qty_without_landed else 0.0
            
            lst.append({
                'product_categ': move.product_id.categ_id.name,
                'product_name' : move.product_id.name,
                'supp_name': move.picking_id.partner_id.name,
                'material_per_unit':per_unit_without_landed,
                'material_total_value': total_value_without_landed,
                'landed_costs': self._get_landed_cost(move),
                # 'total_cost_per_unit':total_cost_per_unit,
                # 'total_cost_value': total_cost_value,
                # 'unit_cost_avg': total_cost_per_unit,
                'sales_price': move.product_id.list_price,
                'total_qty_without_landed':total_qty_without_landed
            })
        return lst
    
    def _get_landed_cost(self, move):
        return self.env['stock.valuation.adjustment.lines'].search([
                                                ('move_id','=', move.id),
                                                ('product_id','=',move.product_id.id)])


    def get_product_with_category(self, data, workbook, sheet, landed_cost_template):
        format_string = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'center', 'valign': 'vcenter', 'bold': True, 'text_wrap': True, 'border': True})
        format_numeric = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 10, 'align': 'center', 'valign': 'vcenter', 'num_format': '#,##0.00', 'bold': True, 'text_wrap': True, 'border': True})

        category_name_format = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 11, 'font_color': 'white', 'align': 'left', 'bold': True, 'valign': 'vcenter', 'bg_color': '#002060', 'text_wrap': True,  'border': True})        
        product_values_aggre_format = workbook.add_format(
            {'font_name': 'Arial', 'font_size': 11, 'num_format': '#,##0.00', 'font_color': 'white', 'align': 'center', 'bold': True, 'valign': 'vcenter', 'bg_color': '#002060', 'text_wrap': True,  'border': True})        

        location_ids = self.env['stock.location'].search([('company_id.id','=',data.company_id.id),('usage','=','internal')])
        categ_records = self.env['product.category']
        if data.product_by == 'categ' and not data.product_category:
            records = categ_records.search([])
            sorted_category = [*set(records)]
            lst = [cat.id for cat in  sorted_category if cat.product_count > 0]
            categ_records = self.env['product.category'].browse(lst)
        elif data.product_by == 'categ' and data.product_category:
            category = data.product_category
            category += category.child_id
            category += category.mapped('child_id')
            category += category.mapped('child_id')
            sorted_category = [*set(category)]
            lst = [cat.id for cat in  sorted_category if cat.product_count > 0]
            categ_records = self.env['product.category'].browse(lst)

        cate_products = self.env['product.product']
        if categ_records:
            cate_products = self.env['product.product'].search([('categ_id.id', 'in', categ_records.ids), ('type', '=', 'consu')])
        else:
            cate_products = self.env['product.product'].search([('id', 'in', data.product_ids.ids), ('type', '=', 'consu')])

        row = 7
        for product in cate_products:
        # for product in cate_products.filtered(lambda r:r.id == 2539):
            col = 0
            summary = self.get_records(data, landed_cost_template, locations=location_ids, product_id=product)
            if summary:
                first_row = row
                move_count = len(summary)
                grand_landed_per_unit = grand_total_landed_cost = 0.0
                grand_cost_per_unit = grand_total_cost = 0.0
                avg_material_per_unit = sum(summ['material_per_unit'] for summ in summary) / move_count
                grand_material_total_value = sum(summ['material_total_value'] for summ in summary)
                sheet.merge_range(row, col, row,col+2, product.name, category_name_format)
                sheet.write(row, col+3, avg_material_per_unit, product_values_aggre_format)
                sheet.write(row, col+4, grand_material_total_value, product_values_aggre_format)
                first_col = col+5
                # *************************[Landed Cost line Section]**************************
                summ_list = []
                for summ in summary:
                    col = 0
                    sheet.set_row(row+1, 30)
                    sheet.write(row+1, col, summ['product_categ'], format_string)
                    sheet.write(row+1, col+1, summ['product_name'], format_string)
                    sheet.write(row+1, col+2, summ['supp_name'], format_string)
                    sheet.write(row+1, col+3, summ['material_per_unit'], format_numeric)
                    sheet.write(row+1, col+4, summ['material_total_value'], format_numeric)
                    col = 5
                    total_landed_cost = 0.0
                    landed_per_unit = 0.0
                    for templ in landed_cost_template:
                        total_addtional_value = 0.0
                        total_qty = 0.0
                        per_unit = 0.0
                        filter_line = summ['landed_costs'].filtered(lambda r:r.cost_line_id.product_id.id == templ.id)
                        if filter_line and filter_line[0].cost_id.id in filter_line[0].move_id.stock_valuation_layer_ids.mapped('stock_landed_cost_id').ids:
                            total_addtional_value = filter_line[0].additional_landed_cost
                            total_landed_cost += total_addtional_value
                            total_qty = filter_line[0].quantity
                            per_unit = total_addtional_value / total_qty if total_qty else 0.0
                            landed_per_unit += per_unit
                        summ_list.append({
                            templ.id : {
                                'unit_price': per_unit,
                                'value': total_addtional_value
                            }
                        })
                        sheet.write(row+1, col, per_unit, format_numeric)
                        sheet.write(row+1, col+1, total_addtional_value, format_numeric)
                        col += 2
                    grand_landed_per_unit += landed_per_unit
                    grand_total_landed_cost += total_landed_cost
                    sheet.write(row+1, col, landed_per_unit, format_numeric)
                    sheet.write(row+1, col+1, total_landed_cost, format_numeric)
                    
                    total_cost_value = summ['material_total_value'] + total_landed_cost
                    total_cost_per_unit = total_cost_value / summ['total_qty_without_landed'] if summ['total_qty_without_landed'] else 0.0
                    grand_cost_per_unit += total_cost_per_unit
                    grand_total_cost += total_cost_value
                    
                    # sheet.write(row+1, col+2, summ['total_cost_per_unit'], format_numeric)
                    # sheet.write(row+1, col+3, summ['total_cost_value'], format_numeric)
                    sheet.write(row+1, col+2, total_cost_per_unit, format_numeric)
                    sheet.write(row+1, col+3, total_cost_value, format_numeric)
                    
                    
                    sheet.write(row+1, col+4, summ['sales_price'], format_numeric)
                    row += 1
                # *************************[end Landed Cost line Section]**************************
                for templ in landed_cost_template:
                    unit_price = sum([d[templ.id]['unit_price'] for d in summ_list if d.get(templ.id, False)]) / move_count
                    value = sum([d[templ.id]['value'] for d in summ_list if d.get(templ.id, False)])
                    sheet.write(first_row, first_col,unit_price , product_values_aggre_format)
                    sheet.write(first_row, first_col+1,value , product_values_aggre_format)
                    first_col += 2
                sheet.write(first_row, col, grand_landed_per_unit/move_count, product_values_aggre_format)
                sheet.write(first_row, col+1, grand_total_landed_cost, product_values_aggre_format)
                
                # avg_total_cost_per_unit = sum(summ['total_cost_per_unit'] for summ in summary) / move_count
                # grand_total_cost_value = sum(summ['total_cost_value'] for summ in summary)
                
                sheet.write(first_row, col+2, grand_cost_per_unit, product_values_aggre_format)
                sheet.write(first_row, col+3, grand_total_cost, product_values_aggre_format)
                sheet.write(first_row, col+4, sum(summ['sales_price'] for summ in summary) / move_count, product_values_aggre_format)
                row += 1