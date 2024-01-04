# -*- coding: utf-8 -*-
from odoo import fields, models, api, _
import random as r
from lxml import etree


class SubscriptionDetails(models.Model):
    _name = 'subscription.details'
    _description = 'Subscriptions Details'
    _inherit = ['portal.mixin', 'mail.thread', 'mail.activity.mixin']

    @api.model
    def fields_view_get(self, view_id=None, view_type=None, toolbar=False, submenu=False):
        res = super().fields_view_get(view_id=view_id,
                                      view_type=view_type, toolbar=toolbar, submenu=submenu)
        doc = etree.XML(res['arch'])
        for element in doc.xpath("//form | //tree"):
            element.set("create", 'false')
        res['arch'] = etree.tostring(doc)
        return res

    # Customer Details #
    partner_id = fields.Many2one('res.partner', 'Customer', readonly=1)
    name = fields.Char(string="Name", readonly=1)
    email = fields.Char(string="Email", readonly=1)
    mobile = fields.Char(string="Mobile", readonly=1)

    # Key Details #
    key_id = fields.Many2one('master.licenses', 'Ref. Code', readonly=1)
    product_id = fields.Many2one('product.product', string="Product", readonly=1)
    label = fields.Char('Label', readonly=1)

    # For OTP #
    vcode = fields.Integer(string='Verification Code', readonly=1)

    # Dealer Details #
    dealer_id = fields.Many2one('res.partner', 'Dealer Dispatched To', readonly=1)

    def otp_gen(self):
        otp = ""
        for i in range(6):
            otp += str(r.randint(1, 9))
        return otp

    def generate_otp(self):
        for res in self:
            c_otp = res.otp_gen()
            res.sudo().write({'vcode': c_otp})

    def send_otp_email(self):
        for rec in self:
            if rec.email:
                rec.generate_otp()
                template = self.env.ref(
                    'eset_redeem.email_template_signup_otp_valid')
                if template:
                    self.env['mail.template'].browse(
                        template.id).send_mail(rec.id, force_send=True)
