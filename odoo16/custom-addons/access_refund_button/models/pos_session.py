from odoo import fields,models,api


class POSSession(models.Model):
    _inherit = 'pos.session'

    def _loader_params_res_users(self):
        result=super()._loader_params_res_users()
   
        result['search_params']['fields'].extend(['is_refund_button',])
        return result
    
    def _loader_params_hr_employee(self):
        result=super()._loader_params_hr_employee()
   
        result['search_params']['fields'].extend(['is_refund_button',])
        return result


	    