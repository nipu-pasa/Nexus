# -*- coding: utf-8 -*-

from odoo import models, fields

class HrEmployee(models.Model):
    _inherit = 'hr.department'

    dest_location_id = fields.Many2one(
        'stock.location',
        string='Destination Location',
    )

    alternate_dept_manager = fields.Many2many(
        'hr.employee',
        string='Alternate Manager',
    )

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
