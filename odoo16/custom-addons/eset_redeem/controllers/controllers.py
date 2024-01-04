# -*- coding: utf-8 -*-
from odoo.http import request
from odoo import http, _
import json


class ESETController(http.Controller):
    
    @http.route('/validate-otp-key', csrf=False, type="http", methods=['POST'], auth="user", website=True)
    def check_otp_code(self, **kw):
        OTP = kw.get('OTP').strip()
        label = kw.get('Label').strip()
        eset_id = request.session['kid']
        eset_subscription_id = request.env['subscription.details'].sudo().browse(eset_id)

        if eset_subscription_id and str(eset_subscription_id.vcode) == str(OTP):
            product_id = eset_subscription_id.key_id.product_id.id
            activation_id = request.env['activation.key.details'].sudo().search(
                    [('product_id', '=', product_id), ('reference_id', '=', eset_subscription_id.key_id.id)], limit=1)
            if activation_id:
                key = activation_id.sudo()._decrypt_key()
                result = {'result': 'Found', 'key': key}
            else:
                activation_id = request.env['activation.key.details'].sudo().search(
                    [('product_id', '=', product_id), ('state', '=', 'not_activated')], order="create_date asc")
                if activation_id:
                    key = activation_id[0].sudo()._decrypt_key()
                    eset_subscription_id.key_id.sudo().write(
                        {'state': 'redeem'})
                    eset_subscription_id.sudo().write({'label': label})
                    activation_id[0].sudo().write(
                        {'state': 'activated', 'reference_id': eset_subscription_id.key_id.id})
                    result = {'result': 'Found', 'key': key}
                else:
                    result = {'result': 'Not Found'}
        else:
            result = {'result': 'Not Found'}

        return json.dumps(result)

    @http.route('/validate-security-key', csrf=False, type="http", methods=['POST'], auth="user", website=True)
    def check_code(self, **kw):

        security = kw.get('security').strip().upper()
        reference = kw.get('reference').strip().upper()

        ref_id = request.env['master.licenses'].sudo().search(
            [('security_key', '=', security), ('lot_id.name', '=', reference), ('state', '!=', 'cancel')], limit=1)

        if not ref_id:
            result = {'result': 'Not Found'}
        else:
            subscription_id = request.env['subscription.details'].sudo().search(
                [('key_id', '=', ref_id.id), ('key_id.state', '=', 'redeem')], limit=1)

            if subscription_id and subscription_id.partner_id.id != request.env.user.partner_id.id:
                result = {'result': 'Not Found'}
            else:
                result = {
                    'result': 'Found',
                    'product_id': ref_id.product_id.id,
                    'product_name': ref_id.product_id.name
                }

        return json.dumps(result)

    @http.route('/check-subscription-details', csrf=False, type="http", methods=['POST'], auth="user", website=True)
    def create_subscription_record(self, **kw):
        customer_obj = request.env.user.partner_id
        security_key = kw.get('security', '').strip().upper()
        reference_code = kw.get('reference', '').strip().upper()
        mobile = f"{kw.get('country_code', '')}{kw.get('mobile', '')}"
        if not mobile and customer_obj.phone:
            mobile = customer_obj.phone or ''

        ref_id = request.env['master.licenses'].sudo().search(
            [('security_key', '=', security_key), ('lot_id.name', '=', reference_code), ('state', '!=', 'cancel')], limit=1)

        if not ref_id:
            result = {'result': 'Not Found'}
            return json.dumps(result)

        if not customer_obj.mobile or not customer_obj.phone:
            customer_obj.sudo().write({
                'phone': mobile if mobile else customer_obj.phone,
                'mobile': mobile if mobile else customer_obj.mobile
            })
            
        if customer_obj.phone:
            mobile = customer_obj.phone

        render_values = {
            'name': customer_obj.name,
            'email': customer_obj.email,
            'partner_id': customer_obj.id,
            'key_id': ref_id.id,
            'product_id': ref_id.product_id.id,
            'mobile': mobile if mobile else customer_obj.mobile,
        }

        eset_obj = request.env['subscription.details'].sudo().search(
            [('key_id', '=', ref_id.id)], limit=1)

        if not eset_obj:
            eset_subscription_id = request.env['subscription.details'].sudo().create(
                render_values)
        else:
            eset_subscription_id = eset_obj

        if eset_subscription_id.key_id.state == 'not_redeem':
            eset_subscription_id.sudo().write(render_values)

        eset_subscription_id.sudo().send_otp_email()
        request.session['kid'] = eset_subscription_id.id
        result = {'result': 'Found'}
        return json.dumps(result)

    def _get_city_list(self):
        return request.env['res.city'].sudo().search(
            [('country_id.id', '=', 167)])

    @http.route('/resend-otp-code', type="http", methods=['POST'], auth="user", website=True, csrf=False)
    def resend_otp(self, **kw):
        resend = kw.get('resend')
        kid = http.request.session.get('kid')
        eset_subscription_id = http.request.env['subscription.details'].sudo().search(
            [('id', '=', kid), ('partner_id', '=',http.request.env.user.partner_id.id)],limit=1)
        result = {}

        if eset_subscription_id:
            if resend == 'true':
                eset_subscription_id.send_otp_email()
            result['result'] = kid

        return json.dumps(result)

    @http.route('/GetActivationCode', type='http', auth="user", website=True)
    def menu_call(self, **kw):
        user_partner = request.env.user.partner_id

        if user_partner != request.env.ref('base.public_partner'):
            mobile = user_partner.phone
            city_list = self._get_city_list()

            return request.render("eset_redeem.eset_redeem_template_view", {
                'mobile': mobile,
                'city_list': city_list,
            })

    @http.route(['/GetActivationCode/otp-verify/<int:kid>'], type='http', auth="user", website=True, methods=['GET', 'POST'])
    def otp_verification(self, kid=None, **post):
        if kid:
            request.session['kid'] = kid
            eset_subscription_id = request.env['subscription.details'].sudo().search(
                [('id', '=', kid), ('partner_id', '=', request.env.user.partner_id.id)], limit=1)
            if eset_subscription_id:
                eset_subscription_id.send_otp_email()
                return request.render("eset_redeem.eset_redeem_otp_template_view", {'name': eset_subscription_id.label})
            return request.redirect('/')
        return request.redirect('/')
    
    @http.route('/GetActivationCode/key', type='http', methods=['POST'], auth="user", website=True)
    def otp_verify(self, **kw):
        vcode = kw.get('otp').strip()
        eset_id = request.session['kid']

        eset_subscription_id = request.env['subscription.details'].sudo().browse(eset_id)

        if eset_subscription_id and str(eset_subscription_id.vcode) == vcode:
            product_id = eset_subscription_id.key_id.product_id.id
            activation_id = request.env['activation.key.details'].sudo().search(
                    [('product_id', '=', product_id), ('reference_id', '=', eset_subscription_id.key_id.id)], limit=1)
            if activation_id:
                key = activation_id.sudo()._decrypt_key()
                result = {'result': 'Found', 'key': key}
            else:
                return request.render("eset_redeem.opt_validation_failed", {})
        return request.render("eset_redeem.opt_validation_failed", {})
