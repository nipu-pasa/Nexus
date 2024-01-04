# -*- coding: utf-8 -*-
from odoo import fields, models, _


class CancelWizard(models.TransientModel):
    _name = 'eset.cancel.wizard'

    reason = fields.Text('Reason', required=True, copy=False)

    def action_cancel(self):
        if self.env.context.get('active_model') and self.env.context.get('active_id'):
            key_id = self.env[self.env.context.get('active_model')].browse(
                self.env.context.get('active_id'))
            if key_id:
                key_id.sudo().write({
                    'state': 'cancel'
                })
                key_id.key_cancel_ids.sudo().create({
                    'key_id': key_id.id,
                    'reason': self.reason,
                    'cancel_by': self.env.user.id,
                    'cancel_date': fields.Date.today(),
                    'prev_security_key': key_id.security_key,
                })
