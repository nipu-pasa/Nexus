from odoo import models, fields


class ResCompanyInheritedSal(models.Model):
    _inherit = "res.company"

    advance_sal_acc = fields.Many2one('account.account', string='Advance Sal Acc(CR)')
    ssf_pay_acc = fields.Many2one('account.account', string='SSF Fund Acc(CR)')
    cit_pay_acc = fields.Many2one('account.account', string='CIT Fund Acc(CR)')
    tds_pay_acc = fields.Many2one('account.account', string='TDS Payable Acc(CR)')
    sal_pay_acc = fields.Many2one('account.account', string='Salary Payable Acc(CR)')
    sal_recovery_audit_acc = fields.Many2one('account.account', string='Salary for the Recovery Audit(DR)')
    sal_it_dept_acc = fields.Many2one('account.account', string='Salary for the IT Department(DR)')
    sal_and_allow_acc = fields.Many2one('account.account', string='Salary & Allowances(DR)')
	
 
class SalResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    advance_sal_acc = fields.Many2one('account.account', string='Advance Sal Acc(CR)',related='company_id.advance_sal_acc', readonly=False)
    cit_pay_acc = fields.Many2one('account.account', string='CIT Fund Acc(CR)',related='company_id.cit_pay_acc', readonly=False)
    ssf_pay_acc = fields.Many2one('account.account', string='SSF Fund Acc(CR)',related='company_id.ssf_pay_acc', readonly=False)    
    tds_pay_acc = fields.Many2one('account.account', string='TDS Payable Acc(CR)',related='company_id.tds_pay_acc', readonly=False)
    sal_pay_acc = fields.Many2one('account.account', string='Salary Payable Acc(CR)',related='company_id.sal_pay_acc', readonly=False)
    sal_recovery_audit_acc = fields.Many2one('account.account', string='Salary for the Recovery Audit(DR)',related='company_id.sal_recovery_audit_acc', readonly=False)
    sal_it_dept_acc = fields.Many2one('account.account', string='Salary for the IT Department(DR)',related='company_id.sal_it_dept_acc', readonly=False)
    sal_and_allow_acc = fields.Many2one('account.account', string='Salary & Allowances(DR)',related='company_id.sal_and_allow_acc', readonly=False)