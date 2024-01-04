from odoo import models, fields, _
import xlwt
import base64

class PayrollReportInherit(models.TransientModel):
    _name = "payroll.batch.reports"

    batch_id = fields.Many2one('hr.payslip.run', string="Batch ID")
    invoice_data = fields.Char('Name',)
    file_name = fields.Binary('Invoice Excel Report', readonly=True)
    state = fields.Selection([('choose', 'choose'), ('get', 'get')],
                             default='choose')

    month = fields.Selection(
        [('1', 'Janurary'),
         ('2', 'Feburary'),
            ('3', 'March'),
            ('4', 'April'),
            ('5', 'May'),
            ('6', 'June'),
            ('7', 'July'),
            ('8', 'August'),
            ('9', 'September'),
            ('10', 'October'),
            ('11', 'November'),
            ('12', 'December'),
         ('13', 'Dashain')
         ], string="Month")

    def action_payroll_report(self):
        if self.batch_id and not self.month:
            payroll_rep = self.env['hr.payslip.run'].search(
                [('id', '=', self.batch_id.id)])
        elif self.month and not self.batch_id:
            payroll_rep = self.env['hr.payslip.run'].search(
                [('month', '=', self.month)])
        workbook = xlwt.Workbook()
        format0 = xlwt.easyxf(
            'font:height 500,bold True;pattern: pattern solid, fore_colour green;align: horiz center')
        format1 = xlwt.easyxf(
            'font:bold True;pattern: pattern solid, fore_colour gray25;align: horiz center')

        format3 = xlwt.easyxf('align: horiz left')

        sheet = workbook.add_sheet(
            "Payroll_Excel_Report", cell_overwrite_ok=True)
        sheet.col(0).width = int(15*260)
        sheet.col(1).width = int(30*260)
        sheet.col(2).width = int(15*260)
        sheet.col(3).width = int(20*260)
        sheet.col(4).width = int(20*260)
        sheet.col(5).width = int(25*260)
        sheet.col(6).width = int(25*260)
        sheet.col(7).width = int(18*260)
        sheet.col(8).width = int(18*260)
        sheet.col(9).width = int(18*260)
        sheet.col(10).width = int(20*260)
        sheet.col(11).width = int(22*260)
        sheet.col(12).width = int(18*260)
        sheet.col(13).width = int(20*260)
        sheet.col(14).width = int(18*260)
        sheet.col(15).width = int(18*260)
        sheet.col(16).width = int(18*260)
        sheet.col(17).width = int(18*260)
        sheet.col(18).width = int(18*260)
        sheet.col(19).width = int(18*260)
        sheet.col(20).width = int(18*260)
        sheet.col(21).width = int(18*260)
        sheet.col(22).width = int(18*260)
        sheet.col(23).width = int(20*260)
        sheet.col(24).width = int(18*260)
        sheet.col(25).width = int(18*260)
        sheet.col(26).width = int(18*260)
        sheet.col(27).width = int(18*260)
        sheet.col(28).width = int(18*260)
        sheet.col(29).width = int(18*260)
        sheet.col(30).width = int(18*260)
        sheet.col(31).width = int(18*260)
        sheet.col(32).width = int(18*260)
        sheet.col(33).width = int(18*260)
        sheet.col(34).width = int(18*260)
        sheet.col(35).width = int(18*260)
        style2 = xlwt.XFStyle()
        style2.num_format_str = '#,##0.00'
        sheet.write_merge(0, 1, 0, 4, 'Payroll Excel Report', format0)
        sheet.write(2, 0, str("Batch/Month" + ":"), format1)
        if self.batch_id and not self.month:
            sheet.write(2, 1, str(self.batch_id.month), format1)
        elif self.month and not self.batch_id:
            sheet.write(2, 1, str(self.month), format1)
        sheet.write(3, 0, "Ref", format1)
        sheet.write(3, 1, "Employee Name", format1)
        sheet.write(3, 2, "Job Position", format1)
        sheet.write(3, 3, "Region", format1)
        sheet.write(3, 4, "GRADE 1%", format1)
        sheet.write(3, 5, "Basic Salary", format1)
        sheet.write(3, 6, "Dearness Allowance", format1)
        sheet.write(3, 7, "Communication Allowance", format1)
        sheet.write(3, 8, "Transportation Allowance", format1)
        sheet.write(3, 9, "FA/Expenses", format1)
        sheet.write(3, 10, "Overtime", format1)
        sheet.write(3, 11, "Internet Incentives", format1)
        sheet.write(3, 12, "Long Term Incentives", format1)
        sheet.write(3, 13, "Bonus", format1)
        sheet.write(3, 14, "Bonus Payable", format1)
        sheet.write(3, 15, "Leave Reimbusement", format1)
        sheet.write(3, 16, "Leave Adjustment", format1)
        sheet.write(3, 17, "Absent Hours", format1)
        sheet.write(3, 18, "Absent Ded.", format1)
        sheet.write(3, 19, "Actual Salary ", format1)
        sheet.write(3, 20, "Salary Before Tax", format1)
        sheet.write(3, 21, "PF 10%", format1)
        sheet.write(3, 22, "PF Adjust", format1)
        sheet.write(3, 23, "Gratuity 8.33%", format1)
        sheet.write(3, 24, "Gratuity Adjust", format1)
        sheet.write(3, 25, "Insurance 1.67%", format1)
        sheet.write(3, 26, "Insurance Adjust", format1)
        sheet.write(3, 27, "SSF 31%", format1)
        sheet.write(3, 28, "SSF Adjust", format1)
        sheet.write(3, 29, "CIT", format1)
        sheet.write(3, 30, "SSF Retirement Fund", format1)
        sheet.write(3, 31, "Taxable Salary", format1)
        sheet.write(3, 32, "SST", format1)
        sheet.write(3, 33, "TDS", format1)
        sheet.write(3, 34, "TDS Adjust", format1)
        sheet.write(3, 35, "Advance Salary", format1)
        sheet.write(3, 36, "Net Salary", format1)

        row = 4
        for data in payroll_rep:
            for lines in data.slip_ids:
                sheet.write(row, 0, str(lines.number), format3)
                sheet.write(row, 1, str(lines.employee_id.name), format3)
                sheet.write(row, 2, str(
                    lines.employee_id.job_id.name), format3)
                sheet.write(row, 3, str(
                    lines.employee_id.x_studio_region), format3)
                for line in lines.line_ids:
                    if line.code == 'GRADE':
                        sheet.write(row, 4, (line.total), style2)
                    if line.code == 'BASIC':
                        sheet.write(row, 5, (line.total), style2)
                    if line.code == 'DA':
                        sheet.write(row, 6, (line.total), style2)
                    if line.code == 'COM':
                        sheet.write(row, 7, (line.total), style2)
                    if line.code == 'TRANS':
                        sheet.write(row, 8, (line.total), style2)
                    if line.code == 'FA':
                        sheet.write(row, 9, (line.total), style2)
                    if line.code == 'OTS':
                        sheet.write(row, 10, (line.total), style2)
                    if line.code == 'INTER':
                        sheet.write(row, 11, (line.total), style2)
                    if line.code == 'LONG':
                        sheet.write(row, 12, (line.total), style2)
                    if line.code == 'PERFOR':
                        sheet.write(row, 13, (line.total), style2)
                    if line.code == 'BONUS':
                        sheet.write(row, 14, (line.total), style2)
                    if line.code == 'LEAVE':
                        sheet.write(row, 15, (line.total), style2)
                    if line.code == 'LADJ':
                        sheet.write(row, 16, (line.total), style2)
                    if line.code == 'ABDY':
                        sheet.write(row, 17, (line.total), style2)
                    if line.code == 'ABAMT':
                        sheet.write(row, 18, (line.total), style2)
                    if line.code == 'ACT':
                        sheet.write(row, 19, (line.total), style2)
                    if line.code == 'SBT':
                        sheet.write(row, 20, (line.total), style2)
                    if line.code == 'PF':
                        sheet.write(row, 21, (line.total), style2)
                    if line.code == 'PFA':
                        sheet.write(row, 22, (line.total), style2)
                    if line.code == 'GRA':
                        sheet.write(row, 23, (line.total), style2)
                    if line.code == 'GA':
                        sheet.write(row, 24, (line.total), style2)
                    if line.code == 'INSUR':
                        sheet.write(row, 25, (line.total), style2)
                    if line.code == 'IA':
                        sheet.write(row, 26, (line.total), style2)
                    if line.code == 'SSF':
                        sheet.write(row, 27, (line.total), style2)
                    if line.code == 'SSFA':
                        sheet.write(row, 28, (line.total), style2)
                    if line.code == 'CIT':
                        sheet.write(row, 29, (line.total), style2)
                    if line.code == 'SSFR':
                        sheet.write(row, 30, (line.total), style2)
                    if line.code == 'TXA':
                        sheet.write(row, 31, (line.total), style2)
                    if line.code == 'TOPS':
                        sheet.write(row, 32, (line.total), style2)
                    if line.code == 'TDOS':
                        sheet.write(row, 33, (line.total), style2)
                    if line.code == 'TADJ':
                        sheet.write(row, 34, (line.total), style2)
                    if line.code == 'SAR':
                        sheet.write(row, 35, (line.total), style2)
                    if line.code == 'NET':
                        sheet.write(row, 36, (line.total), style2)
                row += 1
        path = ('/tmp/Payroll_Excel_Report' + '.xls')
        workbook.save(path)
        file = open(path, "rb")
        file_data = file.read()
        out = base64.encodebytes(file_data)
        self.write({'state': 'get', 'file_name': out,
                   'invoice_data': 'Payroll_Excel_Report.xls'})
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'payroll.batch.reports',
            'view_mode': 'form',
            'view_type': 'form',
            'res_id': self.id,
            'target': 'new',
        }

    def action_payroll_bank_report(self):

        if self.batch_id and not self.month:
            payroll_rep = self.env['hr.payslip.run'].search(
                [('id', '=', self.batch_id.id)])
        elif self.month and not self.batch_id:
            payroll_rep = self.env['hr.payslip.run'].search(
                [('month', '=', self.month)])

        workbook = xlwt.Workbook()
        format0 = xlwt.easyxf(
            'font:height 500,bold True;pattern: pattern solid, fore_colour green;align: horiz center')
        format1 = xlwt.easyxf(
            'font:bold True;pattern: pattern solid, fore_colour gray25;align: horiz left')

        format3 = xlwt.easyxf('align: horiz left')
        sheet = workbook.add_sheet(
            "Payroll_Bank_Transfer_sheet", cell_overwrite_ok=True)
        sheet.col(0).width = int(15*260)
        sheet.col(1).width = int(30*260)
        sheet.col(2).width = int(18*260)
        sheet.col(3).width = int(33*260)
        sheet.col(4).width = int(20*260)
        sheet.col(5).width = int(18*260)
        sheet.col(6).width = int(18*260)
        sheet.col(7).width = int(18*260)
        sheet.col(8).width = int(18*260)
        sheet.col(9).width = int(25*260)
        sheet.col(10).width = int(30*260)
        sheet.col(11).width = int(30*260)
        sheet.write_merge(0, 1, 0, 4, 'Payroll Bank Transfer Sheet', format0)
        sheet.write(2, 0, str("Batch/Month" + ":"), format1)
        if self.batch_id and not self.month:
            sheet.write(2, 1, str(self.batch_id.month), format1)
        elif self.month and not self.batch_id:
            sheet.write(2, 1, str(self.month), format1)
        sheet.write(3, 0, "Ref", format1)
        sheet.write(3, 1, "Payment Date", format1)
        sheet.write(3, 2, "Employee Name", format1)
        sheet.write(3, 3, "Net Salary", format1)
        sheet.write(3, 4, "Acc Name", format1)
        sheet.write(3, 5, "Acc Number", format1)
        sheet.write(3, 6, "Bank Name", format1)

        row = 4
        for data in payroll_rep:
            for lines in data.slip_ids:
                sheet.write(row, 0, str(lines.number), format3)
                sheet.write(row, 1, str(lines.payment_dt), format3)
                sheet.write(row, 2, str(lines.employee_id.name), format3)
                if lines.employee_id.bank_account_id:
                    sheet.write(row, 4, str(
                        lines.employee_id.bank_account_id.acc_holder_name), format3)
                    sheet.write(row, 5, str(
                        lines.employee_id.bank_account_id.acc_number), format3)
                    sheet.write(row, 6, str(
                        lines.employee_id.bank_account_id.bank_id.name), format3)
                else:
                    sheet.write(row, 4, "", format3)
                    sheet.write(row, 5, "", format3)
                    sheet.write(row, 6, "", format3)
                for line in lines.line_ids:
                    if line.code == 'NET':
                        sheet.write(row, 3, str(line.total), format3)
                row += 1
        path = ("/tmp/Payroll_Bank_Transfer_sheet.xls")
        workbook.save(path)
        file = open(path, "rb")
        file_data = file.read()
        out = base64.encodebytes(file_data)
        self.write({'state': 'get', 'file_name': out,
                   'invoice_data': 'Payroll_Bank_Transfer_sheet.xls'})
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'payroll.batch.reports',
            'view_mode': 'form',
            'view_type': 'form',
            'res_id': self.id,
            'target': 'new',
        }
