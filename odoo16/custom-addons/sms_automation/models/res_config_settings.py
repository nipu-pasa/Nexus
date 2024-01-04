# -*- coding: utf-8 -*-
from odoo import models, fields, api


class ResCompanyInherited(models.Model):
    _inherit = "res.company"

    xceltext_sms_active  = fields.Boolean(string='Activate XcelText sms api Key', help="Activate XcelText SMS API Key")
    xceltext_sms_api_key  = fields.Char(string='XcelText sms api Key', help="XcelText SMS API Key")
    xceltext_sms_from  = fields.Char(string='XcelText sms Sender Name', help="XcelText SMS Sender Name")
    # sparrow_sms_no = fields.Char(string="Phone Number")
    xceltext_sms_partner = fields.Many2one('res.partner',string="SMS Receiving Partner")

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    xceltext_sms_active  = fields.Boolean(string='Activate XcelText sms api Key',related='company_id.xceltext_sms_active', help="Activate XcelText SMS API Key",readonly=False)
    xceltext_sms_api_key  = fields.Char(string='XcelText sms api Key',related='company_id.xceltext_sms_api_key',help="XcelText SMS API Key",readonly=False)
    xceltext_sms_from  = fields.Char(string='XcelText sms Sender Name',related='company_id.xceltext_sms_from', help="XcelText SMS Sender Name",readonly=False)
    xceltext_sms_partner = fields.Many2one(related='company_id.xceltext_sms_partner',string="SMS Receiving Partner",readonly=False)

    

    # @api.model
    # def get_values(self, fields=None):
	#     res = super(ResConfigSettings, self).get_values()
    #     IrDefault = self.env['ir.default'].sudo()
       
	
	