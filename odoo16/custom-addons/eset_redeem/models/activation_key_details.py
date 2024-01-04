# -*- coding: utf-8 -*-
from odoo import fields, models, api, _
from odoo.exceptions import ValidationError
from cryptography.fernet import Fernet
from lxml import etree


class ActivationKeyDetails(models.Model):
    _name = 'activation.key.details'
    _description = 'Activation Key Details'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'product_id'

    @api.model
    def fields_view_get(self, view_id=None, view_type=None, toolbar=False, submenu=False):
        res = super().fields_view_get(view_id=view_id,
                                      view_type=view_type, toolbar=toolbar, submenu=submenu)
        doc = etree.XML(res['arch'])
        for node_form in doc.xpath("//field[@name='name']"):
            node_form.set("password", 'true')
        res['arch'] = etree.tostring(doc)
        return res

    name = fields.Char('Activation Code')
    product_id = fields.Many2one('product.product', 'Product',
                                 domain="[('tracking', '=', 'serial')]", required=False, tracking=True)
    prod_code = fields.Char('Product Code', related='product_id.default_code',
                            readonly=True)
    reference_id = fields.Many2one('master.licenses', 'Reference Code', readonly=True)
    state = fields.Selection([
        ('not_activated', 'Not Activated'),
        ('activated', 'Activated')], default="not_activated", string="Status")
    
    @api.constrains('name')
    def _check_activation_key_constraint(self):
        """ Activation Key must be unique """
        for record in self:
            key_ids = self.search([('id', '!=', record.id)])
            new_code = record._decrypt_key()
            if any(key._decrypt_key() == new_code for key in key_ids):
                raise ValidationError(_('The Activation Key must be unique!'))

    def _get_encryption_key(self):
        encryption_key = b'nNjpIl9Ax2LRtm-p6ryCRZ8lRsL0DtuY0f9JeAe2wG0='
        return Fernet(encryption_key)

    @api.model
    def create(self, vals):
        # Activation Key Encryption on Create
        fernet = self._get_encryption_key()
        if 'name' in vals:
            password = vals['name']
            encrypted_password = fernet.encrypt(password.encode()).decode()
            vals['name'] = encrypted_password
        return super().create(vals)

    # @api.model
    def write(self, vals):
        for rec in self:
            fernet = self._get_encryption_key()
            if 'name' in vals:
                password = vals['name']
                encrypted_password = fernet.encrypt(password.encode()).decode()
                vals['name'] = encrypted_password
            return super().write(vals)

    def _decrypt_key(self):
        fernet = self._get_encryption_key()
        decrypted_data = fernet.decrypt(self.name.encode()).decode()
        return decrypted_data

    def action_decrypt(self):
        return {
            'name': _('Decrypt'),
            'view_type': 'form',
            'view_mode': 'form',
            'view_id': self.env.ref('eset_redeem.wizard_decrypt_form_view').id,
            'res_model': 'eset.decrypt.wizard',
            'type': 'ir.actions.act_window',
            'target': 'new',
        }
