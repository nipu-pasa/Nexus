# -*- coding: utf-8 -*-
from odoo import fields, models, _


class DecryptWizard(models.TransientModel):
    _name = 'eset.decrypt.wizard'

    passcode = fields.Char('Passcode', required=True, copy=False)
    decrypt_key = fields.Char('Activation Key', readonly=True)
    state = fields.Selection([('pass', 'password'), ('decrypt', 'decrypt')],
                             default='pass')

    def action_decrypt_key(self):
        if self.passcode == 'Nn493&#TwzVG9lZBf*@8qw':
            if self.env.context.get('active_model') and self.env.context.get('active_id'):
                key_id = self.env[self.env.context.get('active_model')].browse(
                    self.env.context.get('active_id'))
                if key_id:
                    decrypt_key = key_id._decrypt_key()
                    ctx = {
                        'default_passcode': self.passcode,
                        'default_decrypt_key': decrypt_key,
                        'default_state': 'decrypt',
                    }
                    return {
                        'name': _('Decrypt'),
                        'view_type': 'form',
                        'view_mode': 'form',
                        'view_id': self.env.ref('eset_redeem.wizard_decrypt_form_view').id,
                        'res_model': 'eset.decrypt.wizard',
                        'type': 'ir.actions.act_window',
                        'target': 'new',
                        'context': ctx,
                    }
