import json
import xmlrpc.client
import requests
from datetime import datetime
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
import nepali_datetime
from num2words import num2words
import logging

_logger = logging.getLogger(__name__)



class MrpProduction(models.Model):
    _inherit = 'mrp.production'
    
    
    
    def prepare_move_line(self, company_id, vals):
        inv_ser_line = []
                    
        for line in vals.get("move_ids", []):
            product = self.env['product.product'].sudo().search([('name', '=', line.get("product_name"))], limit=1)

            if not product:
                product = self.env['product.template'].sudo().create({
                    'name': line.get("product_name"),
                    'type': line.get("product_type"),
                    'is_storable': line.get("is_storable"),
                    'categ_id': self.env['product.category'].sudo().search([('name', '=', line.get("product_categ_name"))], limit=1).id or self.env.ref('product.product_category_all').id,
                    'company_id': False,
                    'uom_id': self.env['uom.uom'].sudo().search([('name', '=', line.get("uom_name"))], limit=1).id or self.env.ref('uom.product_uom_unit').id,
                    'uom_po_id': self.env['uom.uom'].sudo().search([('name', '=', line.get("uom_po_name"))], limit=1).id or self.env.ref('uom.product_uom_unit').id,
                    'list_price': line.get("lst_price"),
                    'standard_price': line.get("standard_price"),
                    'default_code': line.get("default_code"),
                    'barcode': line.get("barcode"),
                })
                product = product.product_variant_id            

            inv_line_values = {
                "product_id": product.id or False,
                "product_uom_qty": line.get("product_uom_qty"),
            }
            inv_ser_line.append((0, 0, inv_line_values))
        return inv_ser_line
    

  

    
    def handle_rpc_request(self, vals):
        if vals and 'request_type' in vals and vals['request_type'] == 'create_draft_mrp':
            company = self.env['res.company'].sudo().search([('id', '=', int(vals.get("company_id")))], limit=1)
            if company:
                already_existed = self.env['mrp.production'].sudo().search([('name', '=', vals.get("name", "")), ('company_id', '=', company.id)], limit=1)
                if already_existed and already_existed.state == 'draft':
                    already_existed.sudo().unlink()


                move_ids = self.sudo().prepare_move_line(company, vals)

                product_name = vals.get("product_name")
                product = self.env['product.product'].sudo().search([('name', '=', product_name)], limit=1)
                
                if not product:
                    product_tmpl = self.env['product.template'].sudo().create({
                        'name': product_name,
                        'type': vals.get("product_type"),
                        'is_storable': vals.get("is_storable"),
                        'categ_id': self.env['product.category'].sudo().search([('name', '=', vals.get("product_categ_name"))], limit=1).id or self.env.ref('product.product_category_all').id,
                        'company_id': False,
                        'uom_id': self.env['uom.uom'].sudo().search([('name', '=', vals.get("uom_name"))], limit=1).id or self.env.ref('uom.product_uom_unit').id,
                        'uom_po_id': self.env['uom.uom'].sudo().search([('name', '=', vals.get("uom_po_name"))], limit=1).id or self.env.ref('uom.product_uom_unit').id,
                        'list_price': vals.get("lst_price"),
                        'standard_price': vals.get("standard_price"),
                        'default_code': vals.get("default_code"),
                        'barcode': vals.get("barcode"),
                    })
                    product = product_tmpl.product_variant_id
                
                bom_id = self.env['mrp.bom'].sudo().search([
                    ('product_tmpl_id', '=', product.product_tmpl_id.id)
                ], limit=1)

                if not bom_id:
                    bom_lines_vals = []
                    for line in vals.get("bom_lines", []):
                        component = self.env['product.product'].sudo().search([('name', '=', line.get("product_name"))], limit=1)
                        if component:
                            bom_lines_vals.append((0, 0, {
                                'product_id': component.id,
                                'product_qty': line.get("product_uom_qty"),
                            }))
                    
                    bom_id = self.env['mrp.bom'].sudo().create({
                        'product_tmpl_id': product.product_tmpl_id.id,
                        'product_qty': vals.get("bom_qty", 1),
                        'type': 'normal',
                        'bom_line_ids': bom_lines_vals
                    })
                
                category_id = self.env['product.category'].sudo().search([('name', '=', vals.get("category_name"))], limit=1)
                
                contractor_pricelist_id = False
                cp_data = vals.get("contractor_pricelist")
                
                if cp_data:
                    cp_name = cp_data.get('contractor_pricelist_name')
                    contractor_pricelist_id = self.env["contractor.pricelist"].sudo().search([
                        ('partner_id.name', '=', cp_name)
                    ], limit=1)


                    if not contractor_pricelist_id:
                        contractor_lines_vals = []
                        for line in cp_data.get("contractor_lines", []):
                            product_cp = self.env['product.product'].sudo().search([('name', '=', line.get("product_name"))], limit=1)
                            product_categ = self.env['product.category'].sudo().search([('name', '=', line.get("product_category_name"))], limit=1)
                            if product_cp or product_categ:
                                contractor_lines_vals.append((0, 0, {
                                    'product_id': product_cp.id if product_cp else False,
                                    'rate': line.get("rate"),
                                    'product_category_id': product_categ.id if product_categ else False,
                                }))
                        
                        debit_account = self.env['account.account'].sudo().search([('code', '=', cp_data.get('contractor_debit_account_code')), ('company_ids', 'in', company.ids)], limit=1)
                        if not debit_account:
                            debit_account = self.env['account.account'].sudo().create({
                                'name': cp_data.get("contractor_debit_account_name"),
                                'code': cp_data.get("contractor_debit_account_code"),
                                'company_ids': company.ids,
                                'account_type': cp_data.get("contractor_debit_account_type"),
                            })

                        credit_account = self.env['account.account'].sudo().search([('code', '=', cp_data.get('contractor_credit_account_code')), ('company_ids', 'in', company.ids)], limit=1)
                        if not credit_account:
                            credit_account = self.env['account.account'].sudo().create({
                                'name': cp_data.get("contractor_credit_account_name"),
                                'code': cp_data.get("contractor_credit_account_code"),
                                'company_ids': company.ids,
                                'account_type': cp_data.get("contractor_credit_account_type"),
                            })

                        partner_id = self.env['res.partner'].sudo().search([('name', '=', cp_name)], limit=1)

                        if not partner_id:
                            partner_id = self.env['res.partner'].sudo().create({
                                'name': cp_name,
                                'is_contractor': True,
                            })
                       

                        contractor_pricelist_id = self.env['contractor.pricelist'].sudo().create({
                            'partner_id': partner_id.id,
                            'debit_account_id': debit_account.id if debit_account else False,
                            'credit_account_id': credit_account.id if credit_account else False,
                            'price_rules_ids': contractor_lines_vals,
                        })
                    
                picking_type_id = self.env['stock.picking.type'].sudo().search([
                    ('name', '=', vals.get("picking_type_name")),
                    ('warehouse_id.name', '=', vals.get("picking_warehouse_name"))
                ], limit=1)


                mrp = self.env["mrp.production"].create({
                    "product_id": product.id,
                    "category_id": category_id.id or False,
                    "product_qty": vals.get("product_qty"),
                    "bom_id": bom_id.id,
                    "name": vals.get("name", ""),
                    "plan_number": vals.get("plan_number", ""),
                    "date_start": vals.get("date_start", fields.Date.today()),
                    "date_finished": vals.get("date_finished", fields.Date.today()),
                    "company_id": company.id,
                    "origin": vals.get("origin", ""),
                    "move_raw_ids": move_ids,
                    "contractor_pricelist_id": contractor_pricelist_id.id if contractor_pricelist_id else False,
                    "picking_type_id": picking_type_id.id if picking_type_id else self.env['stock.picking.type'].sudo().search([('code', '=', 'mrp_operation'), ('company_id', '=', company.id)], limit=1).id,
                    
                })

                mrp.sudo()._compute_contractor_rate_amount()
                mrp.sudo()._onchange_contractor_pricelist_id()
                return True
        return False

    
    def get_rpc_models(self):
        ICP = self.env["ir.config_parameter"].sudo()
        auto_sync, url, db, username, password  = ICP.get_param("sync_b.auto_sync"), ICP.get_param("sync_b.url"), ICP.get_param("sync_b.db"), ICP.get_param("sync_b.login"), ICP.get_param("sync_b.api_key")
        if  not auto_sync:
            return False, False, False, False, False  
        common = xmlrpc.client.ServerProxy('{}/xmlrpc/2/common'.format(url))
        uid = common.authenticate(db, username, password, {})
        models = xmlrpc.client.ServerProxy('{}/xmlrpc/2/object'.format(url))
        return models, db, uid, password,auto_sync
    


    def prepare_stock_move_to_rpc(self, move):
        inv_ser_line = []
        for line in move.move_raw_ids:
            inv_line_values = {
                "product_name": line.product_id.name,
                "product_type": line.product_id.type,
                "is_storable": line.product_id.is_storable,
                "product_uom_qty": line.product_uom_qty,
                "uom_name": line.product_id.uom_id.name or False,
                "uom_po_name": line.product_id.uom_po_id.name or False,
                "lst_price": line.product_id.lst_price or 0.0,
                "standard_price": line.product_id.standard_price or 0.0,
                "default_code": line.product_id.default_code or "",
                "barcode": line.product_id.barcode or "",
                "product_categ_name": line.product_id.categ_id.name or "",
            }
            inv_ser_line.append(inv_line_values)
        return inv_ser_line
    

    def prepare_bom_lines_to_rpc(self, bom):
        bom_line_lst = []
        for line in bom.bom_line_ids:
            bom_line = {
                "product_name": line.product_id.name,
                "product_uom_qty": line.product_qty,
            }
            bom_line_lst.append(bom_line)
        return bom_line_lst



    def get_contractor_pricelist_vals(self, contractor_pricelist_id):
        contractor_line_lst = []
        for line in contractor_pricelist_id.price_rules_ids:
            contractor_line = {
                "rate": line.rate,
                "product_name": line.product_id.name or False,
                "product_type": line.product_id.type,
                "is_storable": line.product_id.is_storable,
                "uom_name": line.product_id.uom_id.name or False,
                "uom_po_name": line.product_id.uom_po_id.name or False,
                "lst_price": line.product_id.lst_price or 0.0,
                "standard_price": line.product_id.standard_price or 0.0,
                "default_code": line.product_id.default_code or "",
                "barcode": line.product_id.barcode or "",
                "product_category_name": line.product_category_id.name or False,
            }
            contractor_line_lst.append(contractor_line)

        return {
            "contractor_pricelist_name": contractor_pricelist_id.partner_id.name or False,
            "contractor_debit_account_code": contractor_pricelist_id.debit_account_id.code or False,
            "contractor_debit_account_name": contractor_pricelist_id.debit_account_id.name or False,
            "contractor_debit_account_type": contractor_pricelist_id.debit_account_id.account_type or False,
            "contractor_credit_account_code": contractor_pricelist_id.credit_account_id.code or False,
            "contractor_credit_account_name": contractor_pricelist_id.credit_account_id.name or False,
            "contractor_credit_account_type": contractor_pricelist_id.credit_account_id.account_type or False,
            "contractor_lines": contractor_line_lst
        }



    def button_mark_done(self):
        res = super(MrpProduction, self).button_mark_done()
        for move in self:
            models, db, uid, password, auto_sync = self.get_rpc_models()
            if auto_sync and models and move.state == 'done':
                result = models.execute_kw(db, uid, password, 'mrp.production', 'handle_rpc_request', [[1],
                    {
                        "request_type": "create_draft_mrp",
                        "product_name": move.product_id.name,
                        "product_type": move.product_id.type,
                        "is_storable": move.product_id.is_storable,
                        "uom_name": move.product_id.uom_id.name or False,
                        "uom_po_name": move.product_id.uom_po_id.name or False,
                        "lst_price": move.product_id.lst_price or 0.0,
                        "standard_price": move.product_id.standard_price or 0.0,
                        "default_code": move.product_id.default_code or "",
                        "barcode": move.product_id.barcode or "",
                        "product_categ_name": move.product_id.categ_id.name,
                        "bom_qty": move.bom_id.product_qty,
                        "category_name": move.category_id.name,
                        "product_qty": move.product_qty,
                        "name": move.name,
                        "plan_number": move.plan_number,
                        "date_start": move.date_start.strftime('%Y-%m-%d %H:%M:%S') if move.date_start else False,
                        "date_finished": move.date_finished.strftime('%Y-%m-%d %H:%M:%S') if move.date_finished else False,
                        "company_name": move.company_id.name,
                        "company_id": move.company_id.id,
                        "origin": move.origin,
                        "move_ids": self.prepare_stock_move_to_rpc(move),
                        "contractor_pricelist": self.get_contractor_pricelist_vals(move.contractor_pricelist_id) if move.contractor_pricelist_id else {},
                        "bom_lines": self.prepare_bom_lines_to_rpc(move.bom_id),
                        "picking_type_name": move.picking_type_id.name if move.picking_type_id else False,
                        "picking_warehouse_name": move.picking_type_id.warehouse_id.name if move.picking_type_id and move.picking_type_id.warehouse_id else False,
                    }])
                _logger.info("RPC request result: %s", result)
        return res
    


    def force_sync(self):
        for move in self:
            models, db, uid, password, auto_sync = self.get_rpc_models()
            if auto_sync and models:
                result = models.execute_kw(db, uid, password, 'mrp.production', 'handle_rpc_request', [[1],
                    {
                        "request_type": "create_draft_mrp",
                        "product_name": move.product_id.name,
                        "product_type": move.product_id.type,
                        "is_storable": move.product_id.is_storable,
                        "uom_name": move.product_id.uom_id.name or False,
                        "uom_po_name": move.product_id.uom_po_id.name or False,
                        "lst_price": move.product_id.lst_price or 0.0,
                        "standard_price": move.product_id.standard_price or 0.0,
                        "default_code": move.product_id.default_code or "",
                        "barcode": move.product_id.barcode or "",
                        "product_categ_name": move.product_id.categ_id.name,
                        "bom_qty": move.bom_id.product_qty,
                        "category_name": move.category_id.name,
                        "product_qty": move.product_qty,
                        "name": move.name,
                        "plan_number": move.plan_number,
                        "date_start": move.date_start.strftime('%Y-%m-%d %H:%M:%S') if move.date_start else False,
                        "date_finished": move.date_finished.strftime('%Y-%m-%d %H:%M:%S') if move.date_finished else False,
                        "company_name": move.company_id.name,
                        "company_id": move.company_id.id,
                        "origin": move.origin,
                        "move_ids": self.prepare_stock_move_to_rpc(move),
                        "contractor_pricelist": self.get_contractor_pricelist_vals(move.contractor_pricelist_id) if move.contractor_pricelist_id else {},
                        "bom_lines": self.prepare_bom_lines_to_rpc(move.bom_id),
                        "picking_type_name": move.picking_type_id.name if move.picking_type_id else False,
                        "picking_warehouse_name": move.picking_type_id.warehouse_id.name if move.picking_type_id and move.picking_type_id.warehouse_id else False,
                    }])
                _logger.info("RPC request result: %s", result)
