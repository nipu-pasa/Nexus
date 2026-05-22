# -*- coding: utf-8 -*-
#################################################################################
#
#    Copyright (c) 2021-Present Nexus Incorporation (<http://www.nexusgurus.com/>)
#
#################################################################################

from odoo import fields, models

class PayslipMassMail(models.TransientModel):
    _name="payroll.mass.mail"
    
    payslip_ids = fields.Many2many('hr.payslip',string="Payslips",required=True)

    def send_mass_ps_mail(self):
        for payslip in self.payslip_ids:
            payslip.action_my_payslip_sent()