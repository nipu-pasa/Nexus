import json
import xmlrpc.client
import requests
from datetime import datetime
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
import nepali_datetime
from num2words import num2words
import logging
import html

_logger = logging.getLogger(__name__)



class AccountMoveInherited(models.Model):
    _inherit = 'account.move'


    sync_state = fields.Selection([
        ('success', 'Success'),
        ('failed', 'Failed'),
    ], string="Connect", tracking=True, copy=False)
    sync_details = fields.Text(string="Details", tracking=True, copy=False)
    
    
    
    def prepare_invoice_line(self, company_id, vals):
        inv_ser_line = []
                    

        for line in vals.get("invoice_lines", []):
            account = self.env['account.account'].sudo().search([('name', '=', line.get("account_name"))], limit=1)
            product = self.env['product.product'].sudo().search([('name', '=', line.get("product_name"))], limit=1)


            tax_ids = []
            for tax_data in line.get("taxes", []):
                name = tax_data.get("name")
                amount = tax_data.get("amount")
                type_tax_use = tax_data.get("type_tax_use")

                # Search an existing tax in this company with same characteristics
                tax = self.env['account.tax'].sudo().search([
                    ('name', '=', name),
                    ('type_tax_use', '=', type_tax_use)
                ], limit=1)

                # If not found, create it
                if not tax:
                    tax = self.env['account.tax'].sudo().create({
                        'name': name,
                        'amount': amount,
                        'type_tax_use': type_tax_use,
                        'company_id': company_id.id,
                    })

                tax_ids.append(tax.id)


            if not product:
                category = self.env['product.category'].sudo().search([('name', '=', line.get("categ_name"))], limit=1)
                if not category:
                    category = self.env.ref('product.product_category_all')

                product = self.env['product.template'].sudo().create({
                    'name': line.get("product_name"),
                    'type': line.get("product_type"),
                    'is_storable': line.get("is_storable", False),
                    'uom_id': self.env['uom.uom'].sudo().search([('name', '=', line.get("uom_name"))], limit=1).id if line.get("uom_name") else self.env.ref('uom.product_uom_unit').id,
                    'uom_po_id': self.env['uom.uom'].sudo().search([('name', '=', line.get("uom_po_name"))], limit=1).id if line.get("uom_po_name") else self.env.ref('uom.product_uom_unit').id,
                    'list_price': line.get("lst_price", 0.0),
                    'standard_price': line.get("standard_price", 0.0),
                    'default_code': line.get("default_code", ""),
                    'barcode': line.get("barcode", ""),
                    'categ_id': category.id,
                })
                product = product.product_variant_id            
            if not account:
                account = self.env['account.account'].sudo().create({
                    'name': line.get("account_name"),
                    'code': line.get("account_code"),
                    'company_ids': company_id.ids,
                    'account_type': line.get("account_type"),
                })
            inv_line_values = {
                "product_id": product.id or False,
                "name": line.get("name"),
                "price_unit": line.get("price_unit"),
                "discount": line.get("discount", 0.0),
                "quantity": line.get("quantity"),
                "tax_ids": tax_ids if vals.get("move_type") in ['in_invoice','in_refund'] else False,
                "account_id": account.id,
                "product_uom_id": self.env['uom.uom'].sudo().search([('name', '=', line.get("product_uom"))], limit=1).id if line.get("product_uom") else line.product.uom_id.id,
            }
            inv_ser_line.append((0, 0, inv_line_values))
        return inv_ser_line
    

    def prepare_entry_lines(self, company_id, vals):
        inv_ser_line = []
        
        for line in vals.get("line_ids", []):
            # account = self.env['account.account'].sudo().search([('name', '=', line.get("account_name")),('company_ids','in', company_id.ids)], limit=1)
            account = self.env['account.account'].sudo().search([('name', '=', line.get("account_name"))], limit=1)

            if not account:
                account = self.env['account.account'].sudo().create({
                    'name': line.get("account_name"),
                    'code': line.get("account_code"),
                    'company_ids': company_id.ids,
                    'account_type': line.get("account_type"),
                })
            
            partner = False

            if line.get('partner_name'):
                partner = self.env['res.partner'].sudo().search([('name', '=', line.get('partner_name'))], limit=1)

                if not partner:
                    partner = self.env['res.partner'].sudo().create({
                        'name': line.get('partner_name'),
                        'is_contractor': True,
                        'company_id': False,
                        'is_company': line.get('is_company', False),
                        'phone': line.get('partner_phone', False),
                        'email': line.get('partner_email', False),
                        'street': line.get('partner_street', False),
                        'mobile': line.get('partner_mobile', False),
                        'vat': line.get('partner_vat', False),
                    })


            print("account partner found:", partner)
            inv_line_values = {
                "name": line.get("name"),
                "account_id": account.id,
                "debit": line.get("debit"),
                "credit": line.get("credit"),
                "partner_id": partner.id if partner else False,
            }
            inv_ser_line.append((0, 0, inv_line_values))
        return inv_ser_line
  

    
    def handle_rpc_request(self, vals):
        if vals and 'request_type' in vals and vals['request_type'] == 'create_invoice':
            company = self.env['res.company'].sudo().search([('id', '=', int(vals.get("company_id")))], limit=1)
            if company:
                already_existed = self.env['account.move'].sudo().search([('name', '=', vals.get("name", "")), ('company_id', '=', company.id)], limit=1)
                if already_existed and already_existed.state != 'posted':
                    already_existed.sudo().unlink()


                inv_ser_line = self.sudo().prepare_invoice_line(company, vals)

                partner = self.env['res.partner'].sudo().search([('name', '=', vals.get("partner_name"))], limit=1)
                if not partner:
                    partner = self.env['res.partner'].sudo().create({
                        'name': vals.get("partner_name", ""),
                        'is_company': vals.get('is_company', False),
                        'phone': vals.get('partner_phone', False),
                        'email': vals.get('partner_email', False),
                        'street': vals.get('partner_street', False),
                        'mobile': vals.get('partner_mobile', False),
                        'vat': vals.get('partner_vat', False),
                        'country_id': self.env['res.country'].sudo().search([('name', '=', vals.get('partner_country_name'))], limit=1).id if vals.get('partner_country_name') else False,
                    })


                journal_name = vals.get("journal_name")
                journal = self.env['account.journal'].sudo().search([
                    ('name', '=', journal_name),
                    ('company_id', '=', company.id)
                ], limit=1)
                
                if not journal:
                    # Determine journal type based on move_type
                    m_type = vals.get("move_type")
                    j_type = 'sale' if m_type in ['out_invoice', 'out_refund'] else 'purchase'
                    
                    journal = self.env['account.journal'].sudo().create({
                        'name': journal_name,
                        'code': vals.get("journal_code", "INV")[:5], # Ensure code is short enough
                        'type': j_type,
                        'company_id': company.id,
                    })

                currency_id =  self.env['res.currency'].sudo().search([('name', '=', vals.get('currency_name'))], limit=1).id if vals.get('currency_name') else False
                

                self.env["account.move"].create({
                    "partner_id": partner.id,
                    "ref": vals.get("ref", ""),
                    "move_type": vals.get("move_type"),
                    "date": vals.get("date", fields.Date.today()),
                    "journal_id": journal.id,
                    "name": vals.get("name", ""),
                    "invoice_date": vals.get("invoice_date", fields.Date.today()),
                    "invoice_date_due": vals.get("invoice_date_due", fields.Date.today()),
                    "company_id": company.id,
                    "invoice_line_ids": inv_ser_line,
                    "narration": html.unescape(vals.get("narration", "")) if vals.get("narration") else "",
                    'pp_no': vals.get("pp_no", ""),
                    'pp_date': vals.get("pp_date", False),
                    'import_vat': vals.get("import_vat", ""),
                    'currency_id': currency_id,
                })
                return True
        elif vals and 'request_type' in vals and vals['request_type'] == 'entry':
            company = self.env['res.company'].sudo().search([('id', '=', int(vals.get("company_id")))], limit=1)
            if company:

                already_existeds = self.env['account.move'].sudo().search([('name', '=', vals.get("name", ""))])

                _logger.info("================== %s========Already Existed: %s===========%s",vals.get("name", ""), already_existeds, already_existeds.mapped('name'))

                for already_existed in already_existeds:
                    if already_existed and already_existed.state != 'posted':
                        already_existed.sudo().unlink()

                    if already_existed and already_existed.state == 'posted':
                        return True


                inv_ser_line = self.sudo().prepare_entry_lines(company, vals)        

                journal = self.env['account.journal'].sudo().search([('name', '=', vals.get("journal_name")),('company_id','=', company.id)], limit=1)
                if not journal:
                    journal = self.env['account.journal'].sudo().create({
                        'name': vals.get("journal_name"),
                        'code': vals.get("journal_code"),
                        'type': 'general',
                        'company_id': company.id,
                    })                
                
                self.env["account.move"].create({
                    "ref": vals.get("ref", ""),
                    "company_id": company.id,
                    "move_type": vals.get("move_type"),
                    "date": vals.get("date", fields.Date.today()),
                    "name": vals.get("name", ""),
                    'journal_id': journal.id,
                    "line_ids": inv_ser_line
                })
                return True
        return False
    


    def update_lines_entry_data(self, vals):
        if vals and 'request_type' in vals and vals['request_type'] == 'entry':
            company = self.env['res.company'].sudo().search([('id', '=', int(vals.get("company_id")))], limit=1)
            if company:
                already_existed = self.env['account.move'].sudo().search([('name', '=', vals.get("name", ""))], limit=1)
                if already_existed:
                    move_lines = already_existed.line_ids
                    for line in vals.get("line_ids", []):
                        lines_to_update = move_lines.filtered(lambda l: l.account_id.name == line.get("account_name"))
                        for l in lines_to_update:
                            partner = self.env['res.partner'].sudo().search([('name', '=', line.get('partner_name'))], limit=1)

                            if not partner:
                                partner = self.env['res.partner'].sudo().create({
                                    'name': line.get('partner_name'),
                                    'is_contractor': True,
                                    'company_id': False,
                                    'is_company': line.get('is_company', False),
                                    'phone': line.get('partner_phone', False),
                                    'email': line.get('partner_email', False),
                                    'street': line.get('partner_street', False),
                                    'mobile': line.get('partner_mobile', False),
                                    'vat': line.get('partner_vat', False),
                                })
                            l.sudo().write({
                                'partner_id': partner.id if partner else False,
                                'name': line.get("name"),
                            })               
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
        _logger.info("RPC Details@@@@@@@@@@@@@@@@@@@@@: %s %s %s %s", models, db, uid, password)
        return models, db, uid, password,auto_sync
    


    def prepare_invoice_line_to_rpc(self, move):
        inv_ser_line = []
        for line in move.invoice_line_ids:
            inv_line_values = {
                "product_name": line.product_id.name or False,
                "product_type": line.product_id.type,
                "is_storable": line.product_id.is_storable,
                "uom_name": line.product_id.uom_id.name or False,
                "uom_po_name": line.product_id.uom_po_id.name or False,
                "product_uom" : line.product_uom_id.name or False,
                "lst_price": line.product_id.lst_price or 0.0,
                "standard_price": line.product_id.standard_price or 0.0,
                "default_code": line.product_id.default_code or "",
                "barcode": line.product_id.barcode or "",
                "categ_name": line.product_id.categ_id.name or "",
                "name": line.name or line.product_id.name or "",
                "price_unit": line.price_unit,
                "discount": line.discount,
                "quantity": line.quantity,
                "is_tax": True if line.tax_ids else False,
                "taxes": [
                    {
                        "name": tax.name,
                        "amount": tax.amount,
                        "type_tax_use": tax.type_tax_use,
                    }
                    for tax in line.tax_ids
                ] if line.tax_ids else [],
                "account_name": line.account_id.name,
                "account_code": line.account_id.code,
                "account_type": line.account_id.account_type,
            }
            inv_ser_line.append(inv_line_values)
        return inv_ser_line



    def prepare_lines_to_rpc(self, move):
        inv_ser_line = []
        for line in move.line_ids:
            inv_line_values = {
                "name": line.name or "",
                "account_name": line.account_id.name,
                "account_code": line.account_id.code,
                "account_type": line.account_id.account_type,
                "debit": line.debit,
                "credit": line.credit,
                "partner_name": line.partner_id.name or False,
                "partner_vat": line.partner_id.vat or False,
                "partner_phone": line.partner_id.phone or False,
                "partner_email": line.partner_id.email or False,
                "partner_street": line.partner_id.street or False,
                "partner_mobile": line.partner_id.mobile or False,
                "is_company": line.partner_id.is_company,
            }
            inv_ser_line.append(inv_line_values)
        return inv_ser_line



    def action_post(self):
        res = super(AccountMoveInherited, self).action_post()
        for move in self:
            models, db, uid, password, auto_sync = self.get_rpc_models()
            if auto_sync and models and move.move_type in ['out_invoice', 'out_refund','in_invoice','in_refund'] and move.state == 'posted':
                try:
                    result = models.execute_kw(db, uid, password, 'account.move', 'handle_rpc_request', [[1], 
                        {
                            "request_type": "create_invoice",
                            "partner_name": move.partner_id.name,
                            "partner_vat": move.partner_id.vat or False,
                            "partner_phone": move.partner_id.phone or False,
                            "partner_email": move.partner_id.email or False,
                            "partner_street": move.partner_id.street or False,
                            "partner_mobile": move.partner_id.mobile or False,
                            "partner_country_name": move.partner_id.country_id.name or False,
                            "is_company": move.partner_id.is_company,
                            "name": move.name, 
                            "move_type": move.move_type,
                            "date": move.date.strftime('%Y-%m-%d') if move.date else False,
                            "invoice_date": move.invoice_date.strftime('%Y-%m-%d') if move.invoice_date else False,
                            "invoice_date_due": move.invoice_date_due.strftime('%Y-%m-%d') if move.invoice_date_due else False,
                            "ref": move.ref,
                            "company_name": move.company_id.name,
                            "company_id": move.company_id.id,
                            "invoice_lines": self.prepare_invoice_line_to_rpc(move),
                            "narration": html.escape(str(move.narration)) if move.narration else "",
                            'journal_name': move.journal_id.name,
                            'journal_code': move.journal_id.code,
                            'pp_no': move.pp_no,
                            'pp_date': move.pp_date.strftime('%Y-%m-%d') if move.pp_date else False,
                            'import_vat': move.import_vat,
                            'currency_name': move.currency_id.name,
                        }])
                    _logger.info("##################### 1 RPC request result: %s", result)
                    if result:
                        move.sudo().write({
                            'sync_state': 'success',
                            'sync_details': 'successfully at %s.  returned: %s' % (fields.Datetime.now(), result),
                        })
                    else:
                        move.sudo().write({
                            'sync_state': 'failed',
                            'sync_details': 'returned False at %s. The  server could not process the request.' % fields.Datetime.now(),
                        })
                except Exception as e:
                    _logger.error("failed for invoice %s: %s", move.name, str(e))
                    move.sudo().write({
                        'sync_state': 'failed',
                        'sync_details': 'failed at %s. Error: %s' % (fields.Datetime.now(), str(e)),
                    })
            
            if auto_sync and models and move.move_type == 'entry' and move.journal_id.skip_sync == False:
                try:
                    result = models.execute_kw(db, uid, password, 'account.move', 'handle_rpc_request', [[1], 
                        {
                            "request_type": "entry",
                            "ref": move.ref,
                            "company_name": move.company_id.name,
                            "company_id": move.company_id.id,
                            "move_type": move.move_type,
                            "date": move.date.strftime('%Y-%m-%d') if move.date else False,
                            "name": move.name,
                            'journal_name': move.journal_id.name,
                            'journal_code': move.journal_id.code,
                            "line_ids": self.prepare_lines_to_rpc(move)
                        }])
                    _logger.info("##################### 2 RPC request result: %s", result)
                    if result:
                        move.sudo().write({
                            'sync_state': 'success',
                            'sync_details': 'successfully at %s.  returned: %s' % (fields.Datetime.now(), result),
                        })
                    else:
                        move.sudo().write({
                            'sync_state': 'failed',
                            'sync_details': 'returned False at %s. The  server could not process the request.' % fields.Datetime.now(),
                        })
                except Exception as e:
                    _logger.error("failed for entry %s: %s", move.name, str(e))
                    move.sudo().write({
                        'sync_state': 'failed',
                        'sync_details': 'failed at %s. Error: %s' % (fields.Datetime.now(), str(e)),
                    })
        return res



    def force_sync(self):
        for move in self:
            models, db, uid, password, auto_sync = self.get_rpc_models()
            if auto_sync and models and move.move_type in ['out_invoice', 'out_refund','in_invoice','in_refund']:
                try:
                    result = models.execute_kw(db, uid, password, 'account.move', 'handle_rpc_request', [[1], 
                        {
                            "request_type": "create_invoice",
                            "partner_name": move.partner_id.name,
                            "partner_vat": move.partner_id.vat or False,
                            "partner_phone": move.partner_id.phone or False,
                            "partner_email": move.partner_id.email or False,
                            "partner_street": move.partner_id.street or False,
                            "partner_mobile": move.partner_id.mobile or False,
                            "partner_country_name": move.partner_id.country_id.name or False,
                            "is_company": move.partner_id.is_company,
                            "name": move.name, 
                            "move_type": move.move_type,
                            "date": move.date.strftime('%Y-%m-%d') if move.date else False,
                            "invoice_date": move.invoice_date.strftime('%Y-%m-%d') if move.invoice_date else False,
                            "invoice_date_due": move.invoice_date_due.strftime('%Y-%m-%d') if move.invoice_date_due else False,
                            "ref": move.ref,
                            "company_name": move.company_id.name,
                            "company_id": move.company_id.id,
                            "invoice_lines": self.prepare_invoice_line_to_rpc(move),
                            "narration": html.escape(str(move.narration)) if move.narration else "",
                            'journal_name': move.journal_id.name,
                            'journal_code': move.journal_id.code,
                            'pp_no': move.pp_no,
                            'pp_date': move.pp_date.strftime('%Y-%m-%d') if move.pp_date else False,
                            'import_vat': move.import_vat,
                            'currency_name': move.currency_id.name,
                        }])
                    _logger.info("##################### 1 RPC request result: %s", result)
                    if result:
                        move.sudo().write({
                            'sync_state': 'success',
                            'sync_details': 'successfully at %s.  returned: %s' % (fields.Datetime.now(), result),
                        })
                    else:
                        move.sudo().write({
                            'sync_state': 'failed',
                            'sync_details': 'returned False at %s. The  server could not process the request.' % fields.Datetime.now(),
                        })
                except Exception as e:
                    _logger.error("failed for invoice %s: %s", move.name, str(e))
                    move.sudo().write({
                        'sync_state': 'failed',
                        'sync_details': 'failed at %s. Error: %s' % (fields.Datetime.now(), str(e)),
                    })
            
            if auto_sync and models and move.move_type == 'entry' and move.journal_id.skip_sync == False:
                try:
                    result = models.execute_kw(db, uid, password, 'account.move', 'handle_rpc_request', [[1], 
                        {
                            "request_type": "entry",
                            "ref": move.ref,
                            "company_name": move.company_id.name,
                            "company_id": move.company_id.id,
                            "move_type": move.move_type,
                            "date": move.date.strftime('%Y-%m-%d') if move.date else False,
                            "name": move.name,
                            'journal_name': move.journal_id.name,
                            'journal_code': move.journal_id.code,
                            "line_ids": self.prepare_lines_to_rpc(move)
                        }])
                    _logger.info("##################### 2 RPC request result: %s", result)
                    if result:
                        move.sudo().write({
                            'sync_state': 'success',
                            'sync_details': 'successfully at %s.  returned: %s' % (fields.Datetime.now(), result),
                        })
                    else:
                        move.sudo().write({
                            'sync_state': 'failed',
                            'sync_details': 'returned False at %s. The  server could not process the request.' % fields.Datetime.now(),
                        })
                except Exception as e:
                    _logger.error("failed for entry %s: %s", move.name, str(e))
                    move.sudo().write({
                        'sync_state': 'failed',
                        'sync_details': 'failed at %s. Error: %s' % (fields.Datetime.now(), str(e)),
                    })



    def update_partner_label(self):
        for move in self:
            models, db, uid, password, auto_sync = self.get_rpc_models()            
            if auto_sync and models and move.move_type == 'entry':
                result = models.execute_kw(db, uid, password, 'account.move', 'update_lines_entry_data', [[1], 
                    {
                        "request_type": "entry",
                        "ref": move.ref,
                        "company_name": move.company_id.name,
                        "company_id": move.company_id.id,
                        "move_type": move.move_type,
                        "date": move.date.strftime('%Y-%m-%d') if move.date else False,
                        "name": move.name,
                        'journal_name': move.journal_id.name,
                        'journal_code': move.journal_id.code,
                        "line_ids": self.prepare_lines_to_rpc(move)
                    }])
                _logger.info("##################### 2 RPC request result: %s", result)
