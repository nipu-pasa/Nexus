from odoo import models, fields,_


class PosSession(models.Model):
    _inherit = 'pos.session'

    def _loader_params_res_partner(self):
        result = super()._loader_params_res_partner()
        result['search_params']['fields'].extend(['net_credit_limit', 'credit_check','due_amount'])
        return result