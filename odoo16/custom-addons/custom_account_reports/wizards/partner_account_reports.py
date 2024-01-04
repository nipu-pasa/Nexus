from odoo import api, fields, models


class PartnerReport(models.TransientModel):
    _name = "account.partner.report"
    _description = "Modified partner ledger; Having all invoices lines"

    partner_id = fields.Many2one('res.partner',string="Partner")

    def print_partner_ledger(self):
        data=[]
        report_mod = self.env['report.account.partner.report'].partner_detailed_transactions(self.partner_id)
        docargs = {
            'form':self.read()[0],
            'doc_id': self.id,
            'doc_model': 'account.partner.report',
            'data': report_mod,
        }
        print(data)
        return self.env.ref('custom_account_reports.action_partner_custom_report').report_action(self, data=docargs)