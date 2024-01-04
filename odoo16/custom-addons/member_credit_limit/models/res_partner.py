# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class ResPartner(models.Model):
    _inherit = 'res.partner'

    credit_check = fields.Boolean('Active Credit', compute ='_get_credit_check',help='Activate the credit limit feature', store=True, readonly=False)
    credit_amount_limit = fields.Monetary('Credit Limit',readonly=True)
    added_credit_limit = fields.Monetary('Added Credit Limit',tracking=True)
    net_credit_limit = fields.Monetary('Net Credit Limit' , compute ='_get_net_credit_limit', store=True)
    due_amount = fields.Monetary('Due Amount',compute ='_get_due_amount')


    @api.depends('parent_id','parent_id.credit_check')
    def _get_credit_check(self):
        for rec in self:
            if rec.parent_id:
                rec.credit_check = rec.parent_id.credit_check
            else:
                rec.credit_check = rec.credit_check

    @api.depends('credit_amount_limit', 'added_credit_limit','parent_id','parent_id.net_credit_limit')
    def _get_net_credit_limit(self):
        for rec in self:
            if rec.parent_id:
                rec.net_credit_limit = rec.parent_id.net_credit_limit
            else:
                rec.net_credit_limit = rec.credit_amount_limit + rec.added_credit_limit

    def _get_due_amount(self):
        for rec in self:
            if rec.parent_id:
                rec.update({
                    'due_amount' : rec.parent_id.credit
                })
            else:
                rec.update({
                    'due_amount' : rec.credit
                })
    
    def action_reset_credit_limit(self):
        self.added_credit_limit = 0.0
        
    # # Sync Partner Datas
    # @api.model
    # def sync_partner(self, rec_id):
    #     notifications = []
    #     ssn_obj = self.env['pos.session'].sudo()
    #     partner_fields = ssn_obj._loader_params_res_partner()['search_params']['fields']
    #     partner_obj = self.env['res.partner'].sudo()

    #     partner = partner_obj.with_context(active=True).search_read([('id', '=', rec_id)],partner_fields)
    #     partner_id = partner_obj.search([('id', '=', rec_id)])
    #     partner[0]['net_credit_limit'] = partner_id.net_credit_limit
    #     if partner:
    #         vals = {
    #         'id': [partner[0].get('id')], 
    #         'product': partner,
    #         'access':'pos.sync.partner',
    #         }
    #     notifications.append([self.env.user.partner_id,'res.partner/sync_data',vals])
    #     if len(notifications) > 0:
    #         self.env['bus.bus']._sendmany(notifications)
    #     return True


    # @api.model
    # def create(self, vals):
    #     res = super(ResPartner, self).create(vals)
    #     for rec in res:
    #         rec.sync_partner(rec.id)
    #     return res

    # def write(self, vals):
    #     res = super(ResPartner, self).write(vals)
    #     for rec in self:
    #         rec.sync_partner(rec.id)
    #     return res