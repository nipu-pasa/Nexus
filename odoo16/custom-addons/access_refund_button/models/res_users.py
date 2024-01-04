from odoo import fields,models,api


class ResUsers(models.Model):
    _inherit='res.users'

    is_refund_button=fields.Boolean("Allow Refund")


    @api.onchange('is_refund_button')
    def _update_hr_settings(self):
        for user in self.with_context(active_test=False):
            user.employee_id.update({
                'is_refund_button': user.is_refund_button,
            })


class HrEmployeeBase(models.AbstractModel):
    _inherit = "hr.employee.base"
    
    is_refund_button=fields.Boolean("Allow Refund")