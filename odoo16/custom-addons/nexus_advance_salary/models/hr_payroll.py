# -*- coding: utf-8 -*-
#################################################################################
# Author      : Acespritech Solutions Pvt. Ltd. (<www.acespritech.com>)
# Copyright(c): 2012-Present Acespritech Solutions Pvt. Ltd.
# All Rights Reserved.
#
# This program is copyright property of the author mentioned above.
# You can`t redistribute it and/or modify it.
#
#################################################################################

from odoo import api, fields, models, _


class hr_payslip(models.Model):
    _inherit = 'hr.payslip'
    
    @api.depends('employee_id', 'date_from', 'date_to')
    def salary_cheque(self):
        sal_payment_ids = self.env['salary.payment'].search([
                                                    ('state','=', 'draft'),
                                                    ('adv_sal_req_id.employee_id', '=', self.employee_id.id),
                                                    ('date', '>=', self.date_from),
                                                    ('date', '<=', self.date_to),
                                                    ('adv_sal_req_id.state', '=', 'paid')])
        self.salary_pay_ids = sal_payment_ids

    
    @api.depends('employee_id', 'date_from', 'date_to')
    def compute_salary_next_sal(self):
        adv_sal_req_ids = self.env['hr.advance.salary.request'].sudo().search([
                                                    ('state', '=', 'approved'),
                                                    ('employee_id', '=', self.employee_id.id),
                                                    ('payment_by', '=', 'next_salary'),
                                                    ('next_sal_date', '>=', self.date_from),
                                                    ('next_sal_date', '<=', self.date_to)])
        self.adv_sal_req_ids = adv_sal_req_ids

    salary_pay_ids = fields.One2many('salary.payment', 'adv_sal_req_id', compute="salary_cheque",
                                      string='Payment By')
    adv_sal_req_ids = fields.One2many('hr.advance.salary.request', 'payslip_id', compute='compute_salary_next_sal',
                                      string='Payment By', store=True)

