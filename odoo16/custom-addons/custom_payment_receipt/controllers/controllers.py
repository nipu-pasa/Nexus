# -*- coding: utf-8 -*-
# from odoo import http


# class CustomPaymentReceipt(http.Controller):
#     @http.route('/custom_payment_receipt/custom_payment_receipt', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/custom_payment_receipt/custom_payment_receipt/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('custom_payment_receipt.listing', {
#             'root': '/custom_payment_receipt/custom_payment_receipt',
#             'objects': http.request.env['custom_payment_receipt.custom_payment_receipt'].search([]),
#         })

#     @http.route('/custom_payment_receipt/custom_payment_receipt/objects/<model("custom_payment_receipt.custom_payment_receipt"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('custom_payment_receipt.object', {
#             'object': obj
#         })
