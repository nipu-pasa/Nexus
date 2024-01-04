# -*- coding: utf-8 -*-
from collections import defaultdict
from datetime import timedelta
from odoo import fields, models, _, api


class AccountMove(models.Model):
    _inherit = 'account.move'


    sale_order_template_id = fields.Many2one(
        comodel_name='sale.order.template',
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]")

    def _post(self, soft=True):
        moves = super()._post(soft=soft)
        for move in self:
            if not move.invoice_line_ids.subscription_id:
                continue
            if move.move_type != 'out_invoice':
                if move.move_type == 'out_refund':
                    body = _("The following refund %s has been made on this contract. Please check the next invoice date if necessary.", move._get_html_link())
                    for so in move.invoice_line_ids.subscription_id:
                        so.message_post(body=body)
                continue
            aml_by_subscription = defaultdict(lambda: self.env['account.move.line'])
            for aml in move.invoice_line_ids:
                aml_by_subscription[aml.subscription_id] |= aml
            for subscription, aml in aml_by_subscription.items():
                sale_order = aml.sale_line_ids.order_id
                if subscription != sale_order:
                    continue
                input_dt = subscription.next_invoice_date
                next_month = input_dt.replace(day=28) + timedelta(days=4)
                res = next_month - timedelta(days=next_month.day)
                subscription.next_invoice_date = res
        return moves
    


    partner_id = fields.Many2one(
        'res.partner',
        string='Partner',
        tracking=True,
        states={'draft': [('readonly', False)]},
        check_company=True,
        ondelete='restrict',
        change_default=True
    )

    @api.onchange('partner_id')
    def _operation_onchange(self):
        res = {}
        if self.move_type in ('out_invoice', 'out_refund','out_receipt'):
            res['domain'] = {'partner_id': [
                ('active_member', '=', True)]}
        return res