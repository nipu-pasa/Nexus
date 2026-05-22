# -- coding: utf-8 --
from odoo import api, fields, models


class HrPayslip(models.Model):
    _inherit = 'hr.payslip'

    overtime_ids = fields.Many2many('hr.overtime', string='Overtime', help="Overtime records associated with this payslip.")

    # @api.model
    # def get_inputs(self, contracts, date_from, date_to):
    #     res = super(HrPayslip, self).get_inputs(contracts, date_to, date_from)
        # overtime_type = self.env.ref('nexus_hr_overtime.hr_salary_rule_overtime')
        # contract = self.contract_id
        # overtime_id = self.env['hr.overtime'].search([('employee_id', '=', self.employee_id.id),
        #                                               ('contract_id', '=', self.contract_id.id),
        #                                               ('state', '=', 'approved'), ('is_payslip_paid', '=', False)])
        # overtime_amount = overtime_id.mapped('overtime_amount')
        # cash_amount = sum(overtime_amount)
        # if overtime_id:
        #     self.overtime_ids = overtime_id
        #     input_data = {
        #         'name': overtime_type.name,
        #         'code': overtime_type.code,
        #         'amount': cash_amount,
        #         'contract_id': contract.id,
        #     }
        #     res.append(input_data)
        # return res

    # def action_payslip_done(self):
    #     for recd in self.overtime_ids:
    #         if recd.type == 'cash':
    #             recd.is_payslip_paid = True
    #     return super(HrPayslip, self).action_payslip_done()
