# -*- coding: utf-8 -*-
from odoo import fields, models, _


class HrEmployeeBaseInh(models.AbstractModel):
    _inherit = "hr.employee.base"

    op_manager_id = fields.Many2one('hr.employee', string='Operation Manager',
                                    domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]")

    alternate_manager_ids = fields.Many2many('res.users', 'emp_alternate_manager_rel', 'alternate_manager_id',
                                             domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]")

    current_leave_state = fields.Selection(compute='_compute_leave_status', string="Current Time Off Status",
                                           selection=[
                                               ('draft', 'New'),
                                               ('confirm', 'Waiting Approval'),
                                               ('validate2',
                                                'Waiting Second Approval'),
                                               ('validate1', 'Third Approval'),
                                               ('validate', 'Approved'),
                                               ('refuse', 'Refused'),
                                               ('cancel', 'Cancelled')
                                           ])
