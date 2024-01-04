# -*- coding: utf-8 -*-

from odoo import fields, models, api


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    sandwich_rule_day = fields.Float(
        string='Sandwich Rule Day Count', default=1.0)

    def set_values(self):
        res = super(ResConfigSettings, self).set_values()
        self.env['ir.config_parameter'].set_param(
            'sandwich_rule.sandwich_rule_day', self.sandwich_rule_day)
        return res

    @api.model
    def get_values(self):
        res = super(ResConfigSettings, self).get_values()
        ICPSudo = self.env['ir.config_parameter'].sudo()
        sandwich_rule_day_count = ICPSudo.get_param(
            'sandwich_rule.sandwich_rule_day')
        res.update(
            sandwich_rule_day=float(sandwich_rule_day_count),
        )
        return res
