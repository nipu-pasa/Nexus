# -*- coding: utf-8 -*-
# Part of BrowseInfo. See LICENSE file for full copyright and licensing details.

from odoo import fields, models, api, _

class ResUsers(models.Model):
    _inherit = 'res.users'

    is_allow_remove_orders =fields.Boolean("Allow Remove Orders")

    @api.onchange('is_allow_remove_orders')
    def _update_remove_orders(self):
        for user in self.with_context(active_test=False):
            user.employee_id.update({
                'is_allow_remove_orders': user.is_allow_remove_orders,
            })


class HrEmployeeBase(models.AbstractModel):
    _inherit = "hr.employee.base"

    is_allow_remove_orders =fields.Boolean("Allow Remove Orders")