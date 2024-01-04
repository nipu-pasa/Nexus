# -*- coding: utf-8 -*-
# Part of Nexus Incorporation. See LICENSE file for full copyright and licensing details.
from odoo import fields, models, api, _
import requests
import re
import json
from odoo.exceptions import ValidationError
from odoo.exceptions import UserError
import logging
_logger = logging.getLogger(__name__)


class SmsAutomation(models.Model):
    _name = 'sms.automation'
    _description = 'Sms Automation'
    _inherit = 'mail.thread'
    _rec_name = 'subject'

    recepient_ids = fields.Many2many('res.partner')
    subject = fields.Char('Subject')
    message = fields.Text('Message')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('sent', 'Sent'), ('cancel', 'Cancel')], default="draft")
    recepient_count = fields.Integer(
        string="Recepient Count", compute='_compute_count', readonly=True, store=True)
    source_sms = fields.Char('Origin', readonly=True)
    type_sms = fields.Selection([
        ('mass_sms', 'Mass Sms'),
        ('sale_sms', 'Sale Sms'), ('invoice_sms', 'Invoice SMS'), ('delivery_sms', 'Delivery Sms'), ('helpdesk_sms', 'Helpdesk Sms'), ('others', 'Others')], string="Sms Type", default="mass_sms", readonly=True)
    response = fields.Char('Response', track_visibility='always')

    @api.depends('recepient_ids')
    def _compute_count(self):
        for record in self:
            record.recepient_count = len(record.recepient_ids)

    def action_send_sms(self):
        xceltext_sms_active = self.env.company.xceltext_sms_active
        xceltext_sms_api_key = self.env.company.xceltext_sms_api_key
        xceltext_sms_from = self.env.company.xceltext_sms_from
        otp = self.env['stock.picking'].browse(self.env.context.get('active_id'))
        otp.is_email_sent = True
        _logger.info("################Sparrow SMS#############")
        _logger.info(xceltext_sms_active)
        _logger.info("################Sparrow SMS#############")
        _logger.info(xceltext_sms_api_key)
        _logger.info("################Sparrow SMS#############")
        _logger.info(xceltext_sms_from)

        if xceltext_sms_active and xceltext_sms_api_key and xceltext_sms_from:
            k = []
            for partner in self.recepient_ids:
                _logger.info("################Numbers#############")
                _logger.info(partner.mobile)
                s = partner.mobile
                s = str(s)
                s = s.replace(' ', '')
                s = s.replace('-', '')
                mobile = s[-10:]
                ntc = re.compile("[9][8][46][0-9]{7}")
                ncell = re.compile("[9][8][0-2][0-9]{7}")
                ntc_pst = re.compile("[9][8][5][0-9]{7}")
                smartcell = re.compile("[9][6][0-9]{8}|[9][8][8][0-9]{7}")
                if ncell.match(mobile):
                    k.append(mobile)
                elif ntc.match(mobile):
                    k.append(mobile)
                elif ntc_pst.match(mobile):
                    k.append(mobile)
                elif smartcell.match(mobile):
                    k.append(mobile)
                else:
                    _logger.info(
                        "################INvalid Numbers#############")
                    _logger.info(mobile)
            _logger.info("################full List#############")
            _logger.info(k)

            def divide_chunks(l, n):
                for i in range(0, len(l), n):
                    yield l[i:i + n]
            k_sp = list(divide_chunks(k, 250))
            _logger.info("################List#############")
            _logger.info(k_sp)

            for i in range(0, len(k_sp)):
                numbers = ""
                numbers = ','.join(k_sp[i])
                _logger.info("################Numbers#############")
                _logger.info(k_sp[i])
                _logger.info("################Total Numbers#############")
                _logger.info(len(k_sp))

                r = requests.get(
                    "https://sms.xceltext.com/api/v1/send-message",
                    params={
                        'API_KEY': xceltext_sms_api_key,
                        'source': xceltext_sms_from,
                        'destination': numbers,
                        'dlr': 1,
                        'type': 1,
                        'message': self.message,
                        'response_format': 'text'
                    })
                status_code = r.status_code
                _logger.info('#######status_code######')
                _logger.info(status_code)
                response = r.text
                self.response = r.text
                _logger.info(response)

                if status_code == 200:
                    _logger.info("Sucessfully Sent Sparrow Sms")
                    self.state = 'sent'
                else:
                    raise UserError(
                        _("No More Credit Message Was not Delivered Or Check Phone number"))
            return True
        else:
            raise UserError(
                _("Please activate SMS and enter API KEY from General Settings."))
        
        

    def action_cancel(self):
        self.state = 'cancel'
