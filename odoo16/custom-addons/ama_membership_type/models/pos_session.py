# -*- coding: utf-8 -*-

from odoo import models, _
import logging
_logger = logging.getLogger(__name__)

class POSSession(models.Model):
    _inherit = 'pos.session'
    
    def _loader_params_res_partner(self):
        res = super(POSSession, self)._loader_params_res_partner()
        fields = res.get('search_params').get('fields')
        fields.extend(['member_number', 'parent_member_number', 'active_member'])
        res['search_params']['fields'] = fields
        return res
