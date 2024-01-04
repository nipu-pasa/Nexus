import logging
import urllib
import html2text

import random as r
from odoo import http, models, fields, api, tools, _
from odoo.http import request
from odoo.exceptions import ValidationError

_logger = logging.getLogger(__name__)

class ConvertMyHtmlText(object):

    def convert_html_to_text(result_txt):
        capt = b'%s' % (result_txt)
        convert_byte_to_str = capt.decode('utf-8')
        return html2text.html2text(convert_byte_to_str)



# class SaleOrder(models.Model):
#     _inherit = 'sale.order'

#     def send_sms_step_one(self):
#         record = self.with_context(proforma=True)
#         dominio = http.request.env['ir.config_parameter'].sudo().get_param('web.base.url')
#         url_preview = self.get_portal_url()
#         format_url = '{}{}'.format(dominio, url_preview)
#         vals ={
#             'doc_ids': self.ids,
#             'doc_model': 'sale.order',
#             'docs': record,
#         }
#         result_txt1 = request.env['ir.ui.view']._render_template("sms_automation.template_sms_quote",values=vals)
#         result_txt = result_txt1.encode()
#         result_link1 =request.env['ir.ui.view']._render_template("sms_automation.template_sms_quote_link", {
#             'doc_ids': self.ids,
#             'doc_model': 'sale.order',
#             'docs': record,
#         })
#         result_link = result_link1.encode()
#         message_txt = ConvertMyHtmlText.convert_html_to_text(result_txt)
#         message_link = ConvertMyHtmlText.convert_html_to_text(result_link)
#         message_with_link = str(message_link).format(link =format_url)

#         return {'type': 'ir.actions.act_window',
#                 'name': _('Send SMS'),
#                 'res_model': 'send.sparrow.sms',
#                 'target': 'new',
#                 'view_mode': 'form',
#                 'context': {'default_partner_id': self.partner_id.id, 'message_txt': message_txt, 'message_link': message_with_link,'default_type_sms': 'sale_sms','default_source_sms': self.name},
#                 }


# class AccountMoves(models.Model):
#     _inherit = 'account.move'

#     def send_sms_step_one(self):

#         record = self.with_context(proforma=True)
#         dominio = http.request.env['ir.config_parameter'].sudo().get_param('web.base.url')
#         url_preview = self.get_portal_url()
#         format_url = '{}{}'.format(dominio, url_preview)

#         result_txt1 = request.env['ir.ui.view']._render_template("sms_automation.template_sms_invoice", {
#             'doc_ids': self.ids,
#             'doc_model': 'sale.order',
#             'docs': record,
#         })
#         result_txt = result_txt1.encode()
#         result_link1 = request.env['ir.ui.view']._render_template("sms_automation.template_sms_invoice_link", {
#             'doc_ids': self.ids,
#             'doc_model': 'sale.order',
#             'docs': record,
#         })
#         result_link = result_link1.encode()

#         message_txt = ConvertMyHtmlText.convert_html_to_text(result_txt)
#         message_link = ConvertMyHtmlText.convert_html_to_text(result_link)
#         message_with_link = str(message_link).format(link =format_url)

#         return {'type': 'ir.actions.act_window',
#                 'name': _('Send SMS'),
#                 'res_model': 'send.sparrow.sms',
#                 'target': 'new',
#                 'view_mode': 'form',
#                 'context': {'default_partner_id': self.partner_id.id, 'message_txt': message_txt, 'message_link': message_with_link,'default_type_sms': 'invoice_sms','default_source_sms': self.name},
#                 }

class StockPickig(models.Model):
    _inherit = ['stock.picking']

    sms_sent = fields.Boolean(default=False)
    otp_code = fields.Integer(string='OTP Code', readonly=1, tracking=True)
    is_email_sent=fields.Boolean(string='Email Sent',defaul=False)

    def otp_gen(self):
        otp = ""
        for i in range(6):
            otp += str(r.randint(1, 9))
            _logger.info("===========otp===============%s====================",otp)
        return otp
    
    def generate_otp(self):
        for res in self:
            c_otp = res.otp_gen()
            _logger.info("==================c_otp=======%s====================",c_otp)
            res.sudo().write({'otp_code': c_otp})
    
    def send_sms_step_one(self):
        self.generate_otp()
        
        record = self.with_context(proforma=True)

        result_txt1 = request.env['ir.ui.view']._render_template("sms_automation.template_sms_stock_picking", {
            'doc_ids': self.ids,
            'doc_model': 'sale.order',
            'docs': record,
        })
        result_txt = result_txt1.encode()

        message_txt = ConvertMyHtmlText.convert_html_to_text(result_txt)

        return {'type': 'ir.actions.act_window',
                'name': _('Send SMS'),
                'res_model': 'send.xceltext.sms',
                'target': 'new',
                'view_mode': 'form',
                'context': {'default_partner_id': self.partner_id.id, 'message_txt': message_txt, 'format_invisible': True,'default_type_sms': 'delivery_sms','default_source_sms': self.name},
                }
        
    def cron_check_scheduled_date(self):
        
        picking_ids = self.env['stock.picking'].sudo().search([])
        for picking in picking_ids:
            if not picking.sms_sent and picking.picking_type_id.code == 'outgoing':
                today = fields.Date.today()
                if picking.scheduled_date.date() > today and (picking.scheduled_date.date() - today).days == 1:
                    record = picking.with_context(proforma=True)
                    result_txt = request.env['ir.ui.view']._render_template("sms_automation.template_sms_stock_picking", {
                        'doc_ids': picking.ids,
                        'doc_model': 'sale.order',
                        'docs': record,
                    })
                    result_txt = result_txt.encode()
                    message_txt = ConvertMyHtmlText.convert_html_to_text(result_txt)
                    # message_txt = self.env['sparrow.sms.default'].sudo().search([('default_template','=',True), ('category','=', 'delivery_sms')], limit=1).default_messege
                    
                    if picking.partner_id and picking.partner_id.mobile:
                        k = [picking.partner_id.id]           
                        SMSobj =self.env['sms.automation'].create({
                            'recepient_ids' :k,
                            'subject': picking.name,
                            'message': message_txt,
                            'source_sms': picking.name,
                            'type_sms': 'delivery_sms',
                        })
                       
                        SMSobj.action_send_sms()
                        picking.sms_sent = True
            