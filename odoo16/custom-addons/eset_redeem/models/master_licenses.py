# -*- coding: utf-8 -*-
from odoo import fields, models, api, _
from odoo.exceptions import ValidationError
import random
import string
from lxml import etree


class GiftCode(models.Model):
    _name = 'master.licenses'
    _description = 'Master Licenses'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'lot_id'

    # @api.model
    # def fields_view_get(self, view_id=None, view_type=None, toolbar=False, submenu=False):
    #     res = super().fields_view_get(view_id=view_id,
    #                                   view_type=view_type, toolbar=toolbar, submenu=submenu)
    #     doc = etree.XML(res['arch'])
    #     for node_form in doc.xpath("//field[@name='security_key']"):
    #         node_form.set("password", 'true')
    #     res['arch'] = etree.tostring(doc)
    #     return res

    product_id = fields.Many2one('product.product', 'Product',
                                 domain="[('tracking', '=', 'serial')]", required=False)
    prod_code = fields.Char('Product Code', related='product_id.default_code',
                            readonly=True)
    lot_id = fields.Many2one('stock.lot', 'Reference Code', domain="[('product_id', '=', product_id)]",
                             required=True)
    security_key = fields.Char(string='Security Key', copy=False, readonly=True)
    state = fields.Selection([
        ('not_redeem', 'Not Redeemed'),
        ('redeem', 'Redeemed'),
        ('cancel', 'Cancelled')], default="not_redeem", string="Status")
    key_cancel_ids = fields.One2many(
        'eset.cancel.code', 'key_id', readonly=True)

    def _generate_security_key(self):
        prefix = ''
        while True:
            random_digits = random.randint(10**(3), 10**4-1)
            alphabets = string.ascii_uppercase
            prefix = ''.join(random.choice(alphabets) for _ in range(4))

            security_key = prefix + str(random_digits)
            if not self.search([('security_key', '=', security_key)]):
                return security_key
    
    @api.constrains('lot_id')
    def _check_ref_code_constraint(self):
        """ Reference code must be unique """
        for reference in self:
            domain = [('id', '!=', reference.id), ('lot_id', '=', reference.lot_id.id)]
            if self.search(domain):
                raise ValidationError(_('The reference code must be unique!'))

    @api.model
    def create(self, vals):
        # Gift Code Generation on Create
        if vals.get('security_key', False) == False:
            vals['security_key'] = self._generate_security_key()
        return super(GiftCode, self).create(vals)

    def action_cancel(self):
        return {
            'name': _('Cancel'),
            'view_type': 'form',
            'view_mode': 'form',
            'view_id': self.env.ref('eset_redeem.wizard_cancel_form_view').id,
            'res_model': 'eset.cancel.wizard',
            'type': 'ir.actions.act_window',
            'target': 'new',
        }

    def update_code(self):
        for rec in self:
            rec['security_key'] = self._generate_security_key()
            rec.state = 'not_redeem'


class GiftCodeCancel(models.Model):
    _name = 'eset.cancel.code'
    _description = 'ESET Cancel Reason'

    reason = fields.Text('Reason', readonly=True)
    cancel_date = fields.Date('Cancel Date', readonly=True)
    prev_security_key = fields.Char(
        string='Previous Security Key', readonly=True)
    key_id = fields.Many2one('master.licenses', 'Key Ref.')
    cancel_by = fields.Many2one('res.users', 'Cancelled By')
