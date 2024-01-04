# -*- coding: utf-8 -*-

import logging
import urllib
import re

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

_logger = logging.getLogger(__name__)

class XceltextSmsDefault(models.Model):
    _name = 'xceltext.sms.default'
    _description = 'Message default in SMS'

    name = fields.Char(string="Title Template")
    default_messege = fields.Text(string="Message Default")
    category = fields.Selection([ ('partner', 'Partner/Contact'),
                                  ('quote', 'Quoting'),
                                  ('sale', 'Sale'),
                                  ('invoice', 'Invoice'),
                                  ('delivery', 'Delivery'),
                                  ('provider', 'Provider'),
                                  ('other', 'Other'),], default='other', string="Category")
    default_template = fields.Boolean('Default Template', default=False)
    
    # @api.constrains('default_template')
    # def check_default_template(self):
    #     check = self.env['sparrow.sms.default'].sudo().search([('default_template','=',True), ('category','=', self.category)])
    #     if len(check) > 1:
    #         raise ValidationError(_('Only one Template can be set as default for one category!!'))
    
    
    
class SendXceltextSms(models.TransientModel):
    _name = 'send.xceltext.sms'
    _description = 'Send XcelText SMS'
    


    partner_id = fields.Many2one('res.partner', domain="[('parent_id','=',partner_id)]")
    default_messege_id = fields.Many2one('xceltext.sms.default')

    name = fields.Char(related='partner_id.name',required=True,readonly=True)
    mobile = fields.Char(related='partner_id.mobile',required=True,readonly=True,help="use country mobile code without the + sign")
    format_message = fields.Selection([('txt', 'Text Plan'),
                                 ('link', 'Link Url'),
                                  ], string="Format Message")
    message = fields.Text(string="Message", required=True)
    format_visible_context = fields.Boolean(default=False)
    source_sms = fields.Char('Origin',readonly=True)
    type_sms = fields.Selection([
        ('mass_sms', 'Mass Sms'),
        ('sale_sms', 'Sale Sms'),('invoice_sms','Invoice SMS'),('delivery_sms', 'Delivery Sms'),('helpdesk_sms', 'Helpdesk Sms'),('others', 'Others')],string="Sms Type", default="mass_sms",readonly=True)

    
    @api.onchange('partner_id')
    def _onchange_partner_id(self):
        self.format_visible_context = self.env.context.get('format_invisible', False)
        self.mobile = self.partner_id.mobile

    @api.onchange('format_message')
    def _onchange_type(self):

        if self.format_message == 'txt' or self.env.context.get('format_invisible'):
            self.message = self.env.context.get('message_txt', False)
        if self.format_message == 'link':
            self.message = self.env.context.get('message_link', False)

    @api.onchange('default_messege_id')
    def _onchange_message(self):

        message = self.default_messege_id.default_messege
        incluid_name = str(message).format(name =self.partner_id.name)

        if message:
            self.message = incluid_name

    def send_sms_xceltext(self):
        if not self.mobile:
            raise ValidationError(_("You must add mobile number in the partner form"))
        else:
            # movil = self.mobile
            # array_int = re.findall("\d+", movil)
            # whatsapp_number = ''.join(str(e) for e in array_int)
            # messege_prepare = u'{}'.format(self.message)
            # messege_encode = urllib.parse.quote(messege_prepare.encode('utf8'))
            # whatsapp_url = 'https://wa.me/{}?text={}'.format(whatsapp_number, messege_encode)           
            
            k = [self.partner_id.id]           
            SMSobj =self.env['sms.automation'].create({
                'recepient_ids' :k,
                'subject': self.source_sms,
                'message': self.message,
                'source_sms': self.source_sms,
                'type_sms': self.type_sms,
            })
            SMSobj.action_send_sms()
            return {'type': 'ir.actions.act_window_close'}
        

