# -*- coding: utf-8 -*-
# Part of BrowseInfo. See LICENSE file for full copyright and licensing details.

from odoo import models, api, _
from odoo.tools import get_lang
from odoo.osv import expression


class AgedPartnerBalanceCustomHandler(models.AbstractModel):
    _inherit = 'account.aged.partner.balance.report.handler'

    
    def _custom_options_initializer(self, report, options, previous_options=None):
        options = super()._custom_options_initializer(report, options, previous_options=previous_options) or {}
        user_divisions = self.env.user.division_ids.ids
        options['division_ids'] = (previous_options or {}).get('division_ids') or user_divisions
        if options['division_ids']:
            dom = [('division_id', 'in', [int(i) for i in options['division_ids']])]
            options['forced_domain'] = expression.AND([options.get('forced_domain') or [], dom])
        return options

 
