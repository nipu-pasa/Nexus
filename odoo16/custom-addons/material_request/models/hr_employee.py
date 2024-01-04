# -*- coding: utf-8 -*-
from odoo import models, fields, _


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    
    request_manager_id = fields.Many2one('res.users',string="Purchase Request")

