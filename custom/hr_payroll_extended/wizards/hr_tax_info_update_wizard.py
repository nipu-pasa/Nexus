from odoo import fields, models, api, _
from odoo.exceptions import UserError

from datetime import datetime
import xlwt
import base64
import nepali_datetime

class HrTaxInfoUpdate(models.TransientModel):
    _name = "hr.tax.info.update.wizard"
    _description = 'Tax Information Update Wizard'

    fiscal_year_id = fields.Many2one(
        'account.fiscal.year', 'Fiscal Year', required=True)
    contract_ids = fields.Many2many(
        'hr.contract', string='Contracts', required=True)

    @api.model
    def default_get(self, fields_list):
        """
        Set default fiscal year based on today's date.
        """
        res = super(HrTaxInfoUpdate, self).default_get(fields_list)
        today = fields.Date.today()
        fiscal_year = self.env['account.fiscal.year'].sudo().search(
            [('date_from', '<=', today), ('date_to', '>=', today)], limit=1)
        if fiscal_year:
            res['fiscal_year_id'] = fiscal_year.id
        return res

    def action_update_tax_book(self):
        """
        Action method to update tax book for the contract.
        """
        for contract in self.contract_ids:
            if not contract.employee_id:
                raise UserError(_("Employee is not defined"))
            if contract.date_start > self.fiscal_year_id.date_to:
                raise UserError(
                    _("Please choose a fiscal year beyond the contract start date"))

            tax_record = self.env['hr.tax.info'].search(
                [('contract_id', '=', contract.id)], limit=1)
            tax_book_name = '{} Tax-Book'.format(contract.name)

            if not tax_record:
                self._create_new_tax_record(contract, tax_book_name)
            else:
                self._update_existing_tax_record(
                    contract, tax_record, tax_book_name)

    def _create_new_tax_record(self, contract, tax_book_name):
        """
        Create a new tax record and update contract and tax book.
        """
        if contract.employee_id.marital == 'single':
            tax_slab_id = self.env.company.single_tax_slab
        elif contract.employee_id.marital == 'married':
            tax_slab_id = self.env.company.couple_tax_slab
        if not tax_slab_id:
            raise UserError(
                _('Please define tax slab before create tax-book.'))
        new_tax_obj = self.env['hr.tax.info'].create({
            'contract_id': contract.id,
            'contract_ref_id': contract.id,
            'fiscal_year_id': self.fiscal_year_id.id,
            'tax_slab_id': tax_slab_id.id,
            'name': tax_book_name,
            'employee_id': contract.employee_id.id,
        })
        self._update_contract_and_tax_book(contract, new_tax_obj)

    def _update_existing_tax_record(self, contract, tax_record, tax_book_name):
        """
        Update existing tax record and create a new one.
        """
        tax_record.write({
            'contract_id': False,
            'name': '{} ({})'.format(tax_book_name, contract.tax_book_count),
            'contract_ref_id': contract.id,
            'state': 'done'
        })
        contract.tax_book_count += 1
        self._create_new_tax_record(contract, tax_book_name)

    def _update_contract_and_tax_book(self, contract, tax_book):
        """
        Update contract and tax book.
        """
        tax_book.compute_tax_sheets()
        contract.write({
            'tax_book_id': tax_book.id,
            'state': 'open'
        })
        

#To Remove Later
class PayrollReportInherit(models.TransientModel):
    _name = "payroll.batch.reports"

    report_type = fields.Selection([
                    ('batch', 'By Batch'),
                    ('month', 'By Month'),
                    ('yearly', 'By Year')
                ], 'Report Type', default='batch', required=True)
    batch_id = fields.Many2one('hr.payslip.run', string="Batch ID")
    invoice_data = fields.Char('Name',)
    file_name = fields.Binary('Invoice Excel Report', readonly=True)
    state = fields.Selection([('choose', 'choose'), ('get', 'get')],
                            default='choose')
    
    is_require_draft = fields.Boolean(string="Require Draft?",default=False)
    def _get_years(self):
        current_year = nepali_datetime.date.from_datetime_date(
            fields.Date.today()).year
        years = [(str(year), str(year))
                for year in range(current_year - 5, current_year + 5)]
        return years

    name = fields.Char(string='Name')
    active = fields.Boolean(string='Active', default=True)
    year_id = fields.Many2one(
        'account.fiscal.year', 'Fiscal Year')
    year_selection = fields.Selection(selection='_get_years', string="Year")
    month_selection = fields.Selection(
        [
            ('1', 'Baishakh'), ('2', 'Jestha'), ('3', 'Asar'), ('4', 'Shrawan'),
            ('5', 'Bhadra'), ('6', 'Aswin'), ('7', 'Kartik'), ('8', 'Mangsir'),
            ('9', 'Poush'), ('10', 'Magh'), ('11', 'Falgun'), ('12', 'Chaitra')
        ], string="Month")
    company_id = fields.Many2one('res.company')

    def action_payroll_report(self):

        if self.report_type == 'batch' and self.batch_id:
            payroll_rep = self.env['hr.payslip.run'].sudo().search([('id','=',self.batch_id.id)])
            if payroll_rep:
                payroll_rep = payroll_rep.slip_ids
        elif self.report_type == 'month' and self.month_selection and self.year_selection:
            # payroll_rep = self.env['hr.payslip.run'].sudo().search([('month_selection','=',self.month_selection), ('year_selection','=',self.year_selection)])
            domain = [
                ('month_selection', '=', self.month_selection),
                ('year_selection', '=', self.year_selection)
            ]
            if not self.is_require_draft:
                domain += [('state', '!=', 'draft')]

            payroll_rep = self.env['hr.payslip'].sudo().search(domain)
        else:
            raise UserError(_('Please Select either Batch ID or Month and Year !!'))

        workbook = xlwt.Workbook()
        format0 = xlwt.easyxf('font:height 500,bold True;pattern: pattern solid, fore_colour green;align: horiz center')
        format1 = xlwt.easyxf('font:bold True;pattern: pattern solid, fore_colour gray25;align: horiz left')
        format3 = xlwt.easyxf('align: horiz left')

        sheet = workbook.add_sheet("Payroll_Excel_Report",cell_overwrite_ok=True)

        sheet.col(0).width = int(15*260)
        sheet.col(1).width = int(30*260)
        sheet.col(2).width = int(18*260)
        sheet.col(3).width = int(33*260)
        sheet.col(4).width = int(20*260)
        sheet.col(5).width = int(18*260)
        sheet.col(6).width = int(18*260)
        sheet.col(7).width = int(18*260)
        sheet.col(8).width = int(25*260)
        sheet.col(9).width = int(25*260)
        sheet.col(10).width = int(25*260)
        sheet.col(11).width = int(25*260)
        sheet.col(12).width = int(25*260)
        sheet.col(13).width = int(25*260)
        sheet.col(14).width = int(25*260)
        sheet.col(15).width = int(25*260)
        sheet.col(16).width = int(25*260)
        sheet.col(17).width = int(25*260)
        sheet.col(18).width = int(25*260)
        sheet.col(19).width = int(25*260)
        sheet.col(20).width = int(25*260)
        sheet.col(21).width = int(25*260)
        sheet.col(22).width = int(25*260)
        sheet.col(23).width = int(25*260)
        sheet.col(24).width = int(25*260)
        sheet.col(25).width = int(25*260)
        sheet.col(26).width = int(25*260)
        sheet.col(27).width = int(30*260)
        sheet.col(28).width = int(30*260)

        style2 = xlwt.XFStyle()
        style2.num_format_str = '#,##0.00'

        sheet.write_merge(0, 1, 0, 4, 'Payroll Excel Report',format0)
        sheet.write(2, 0, str("Batch/Month" +":"), format1)

        if self.batch_id and not self.month_selection:
            sheet.write(2, 1, str(self.batch_id.month_selection), format1)
        elif self.month_selection and not self.batch_id:
            sheet.write(2, 1, str(self.month_selection), format1)

        sheet.write(3, 0, "Ref", format1)
        sheet.write(3, 1, "Employee Name", format1)
        sheet.write(3, 2, "Company", format1)
        sheet.write(3, 3, "Basic Salary", format1)
        sheet.write(3, 4, "Dearness Allownce", format1)
        sheet.write(3, 5, "Special Allownce", format1)
        sheet.write(3, 6, "Other Allownce", format1)
        sheet.write(3, 7, "Gross", format1)
        sheet.write(3, 8, "PF(Employee Contribution)", format1)
        sheet.write(3, 9, "PF(Office Contribution)", format1)
        sheet.write(3, 10, "Gratuity", format1)
        sheet.write(3, 11, "Insurance", format1)
        sheet.write(3, 12, "Cits", format1)
        sheet.write(3, 13, "Total Salary", format1)
        sheet.write(3, 14, "Overtime", format1)
        sheet.write(3, 15, "Penalty Amount", format1)
        sheet.write(3, 16, "Lunch Amount", format1)
        sheet.write(3, 17, "Retirement Fund", format1)
        sheet.write(3, 18, "Interest", format1)
        sheet.write(3, 19, "Taxable salary(V)", format1)
        sheet.write(3, 20, "Loan", format1)
        sheet.write(3, 21, "Salary Advance", format1)
        sheet.write(3, 22, "SST", format1)
        sheet.write(3, 23, "TDS", format1)
        sheet.write(3, 24, "Absent Days", format1)
        sheet.write(3, 25, "Leave Deduction", format1)
        sheet.write(3, 26, "Total Addition", format1)
        sheet.write(3, 27, "Total Deduction", format1)
        sheet.write(3, 28, "Net Salary", format1)

        row = 4
        for lines in payroll_rep:
            # for lines in data.slip_ids:
                sheet.write(row, 0, str(lines.number), format3)
                sheet.write(row, 1, str(lines.employee_id.name), format3)
                sheet.write(row, 2, str(lines.employee_id.company_id.name), format3)
                for line in lines.line_ids:
                    if line.code =='BASIC':
                        sheet.write(row, 3, line.total, style2)
                    if line.code =='DA':
                        sheet.write(row, 4, (line.total), style2)
                    if line.code =='SALW' or line.code =='SALLW':
                        sheet.write(row, 5, (line.total), style2)
                    if line.code =='OHA':
                        sheet.write(row, 6, (line.total), style2)
                    if line.code =='GROSS':
                        sheet.write(row, 7, (line.total), style2)
                    if line.code =='PF' or line.code =='PFO':
                        sheet.write(row, 8, (line.total), style2)
                    if line.code =='PFE':
                        sheet.write(row, 9, (line.total), style2)
                    if line.code =='GRA':
                        sheet.write(row, 10, (line.total), style2)
                    if line.code =='INSUR':
                        sheet.write(row, 11, (line.total), style2)
                    if line.code =='CITS':
                        sheet.write(row, 12, (line.total), style2)
                    if line.code =='TOTALS':
                        sheet.write(row, 13, (line.total), style2)
                    if line.code =='OT':
                        sheet.write(row, 14, (line.total), style2)
                    if line.code =='SA' or line.code =='PA':
                        sheet.write(row, 15, (line.total), style2)
                    if line.code =='LNCH':
                        sheet.write(row, 16, (line.total), style2)
                    if line.code =='RFUD':
                        sheet.write(row, 17, (line.total), style2)
                    if line.code =='INTR':
                        sheet.write(row, 18, (line.total), style2)
                    if line.code =='TXA':
                        sheet.write(row, 19, (line.total), style2)
                    if line.code =='LO':
                        sheet.write(row, 20, (line.total), style2)
                    if line.code =='SAR':
                        sheet.write(row, 21, (line.total), style2)
                    if line.code =='TOPS':
                        sheet.write(row, 22, (line.total), style2)
                    if line.code =='TDOS':
                        sheet.write(row, 23, (line.total), style2)
                    if line.code =='ABDY':
                        sheet.write(row, 24, (line.total), style2)
                    if line.code =='LVAMNT':
                        sheet.write(row, 25, (line.total), style2)
                    if line.code =='TOADD':
                        sheet.write(row, 26, (line.total), style2)
                    if line.code =='TODED':
                        sheet.write(row, 27, (line.total), style2)
                    if line.code =='NET':
                        sheet.write(row, 28, (line.total), style2)
                row += 1

        path = ('/tmp/Payroll_Excel_Report' + '.xls')
        workbook.save(path)
        file = open(path, "rb")
        file_data = file.read()
        out = base64.encodebytes(file_data)
        self.write({'state': 'get', 'file_name': out, 'invoice_data':'Payroll_Excel_Report.xls'})
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'payroll.batch.reports',
            'view_mode': 'form',
            'view_type': 'form',
            'res_id': self.id,
            'target': 'new',
            }

    def action_payroll_bank_report(self):

        if self.batch_id and not self.month_selection:
            payroll_rep = self.env['hr.payslip.run'].sudo().search([('id','=',self.batch_id.id)])
        elif self.month_selection and self.year_selection and not self.batch_id:
            payroll_rep = self.env['hr.payslip.run'].sudo().search([('month_selection','=',self.month_selection), ('year_selection','=',self.year_selection)])

        workbook = xlwt.Workbook()
        format0 = xlwt.easyxf('font:height 500,bold True;pattern: pattern solid, fore_colour green;align: horiz center')
        format1 = xlwt.easyxf('font:bold True;pattern: pattern solid, fore_colour gray25;align: horiz left')
        format3 = xlwt.easyxf('align: horiz left')

        sheet = workbook.add_sheet("Payroll_Bank_Transfer_sheet",cell_overwrite_ok=True)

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

        sheet.write_merge(0, 1, 0, 4, 'Payroll Bank Transfer Sheet',format0)
        sheet.write(2, 0, str("Batch/Month" +":"), format1)

        if self.batch_id and not self.month_selection:
            sheet.write(2, 1, str(self.batch_id.month_selection), format1)
        elif self.month_selection and not self.batch_id:
            sheet.write(2, 1, str(self.month_selection), format1)

        sheet.write(3, 0,"Ref", format1)
        sheet.write(3, 1,"Employee Name", format1)
        sheet.write(3, 2,"Company", format1)
        sheet.write(3, 3,"Net Salary", format1)
        sheet.write(3, 4,"Acc Name", format1)
        sheet.write(3, 5,"Acc Number", format1)
        sheet.write(3, 6,"Bank Name", format1)

        row = 4
        for data in payroll_rep:
            for lines in data.slip_ids:
                sheet.write(row, 0, str(lines.number), format3)
                sheet.write(row, 1, str(lines.employee_id.name), format3)
                sheet.write(row, 2, str(lines.employee_id.company_id.name), format3)
                if lines.employee_id.bank_account_id:
                    sheet.write(row, 4, str(lines.employee_id.bank_account_id.acc_holder_name), format3)
                    sheet.write(row, 5, str(lines.employee_id.bank_account_id.acc_number), format3)
                    sheet.write(row, 6, str(lines.employee_id.bank_account_id.bank_id.name), format3)
                else:
                    sheet.write(row, 4, "", format3)
                    sheet.write(row, 5, "", format3)
                    sheet.write(row, 6, "", format3)
                for line in lines.line_ids:
                    if line.code =='NET':
                        sheet.write(row, 3, str(line.total), format3)
                row += 1

        path = ('/tmp/Payroll_Bank_Transfer_sheet' + '.xls')
        workbook.save(path)
        file = open(path, "rb")
        file_data = file.read()
        out = base64.encodebytes(file_data)
        self.write({'state': 'get', 'file_name': out, 'invoice_data':'Payroll_Bank_Transfer_sheet.xls'})
        return {
               'type': 'ir.actions.act_window',
               'res_model': 'payroll.batch.reports',
               'view_mode': 'form',
               'view_type': 'form',
               'res_id': self.id,
               'target': 'new',
            }


    def action_payroll_year_report(self):

        if self.report_type == 'yearly' and self.year_id:
            domain = [
                    ('date_from', '>=', self.year_id.date_from),
                    ('date_to', '<=', self.year_id.date_to),
                ]
            if not self.is_require_draft:
                    domain.append(('state', '!=', 'draft'))
            payroll_rep = self.env['hr.payslip'].sudo().search(domain)
        else:
            raise UserError(_('Please Select a Fiscal Year!!'))
        workbook = xlwt.Workbook()
        format0 = xlwt.easyxf('font:height 250,bold True;pattern: pattern solid, fore_colour gray25;align: horiz center')
        format1 = xlwt.easyxf('font:bold True;pattern: pattern solid, fore_colour gray25;align: horiz center')
        format2 = xlwt.easyxf('align: horiz center')
        format3 = xlwt.easyxf('font:bold True;pattern: pattern solid, fore_colour pale_blue;align: horiz center')

        sheet = workbook.add_sheet("Payroll_Excel_Report",cell_overwrite_ok=True)

        column_widths = [
                            5, 27, 7, 16, 13, 8, 12, 19, 17, 16, 18, 17,
                            15, 9, 9, 38, 32, 27, 17, 19, 15, 14, 10, 12,
                            10, 12, 10, 10, 8, 9, 9, 5, 5, 5, 9, 17, 15,
                            16, 16, 13, 15, 32, 15, 45
                        ]

        for col, width in enumerate(column_widths):
            sheet.col(col).width = int(width * 260)

        style2 = xlwt.XFStyle()
        style2.num_format_str = '#,##0.00'

        company_name = self.company_id.name if self.company_id else 'Sagar Group'
        company_address = self.company_id.street + ',' + self.company_id.city if self.company_id else 'Kalanki-13, Kathmandu'

        sheet.write_merge(0, 1, 0, 2, company_name, format0)
        sheet.write_merge(2, 2, 0, 2, company_address, format1)
        sheet.write_merge(3, 4, 0, 2, '', format1)
        sheet.write_merge(5, 5, 0, 2, 'SALARY RECOMPUTATION SHEET',format1)
        sheet.write_merge(5, 5, 7, 10, 'Allowances',format1)
        sheet.write_merge(5, 5, 22, 33, 'Tax Slab Calculation',format1)

        sheet.set_panes_frozen(True)
        sheet.set_horz_split_pos(7)
        sheet.set_vert_split_pos(3)

        headers = [
            "S.N.",
            "Employee Name",
            "Count",
            "Employee Status",
            "Marital Status",
            "Gender",
            "Basic Salary",
            "Dearness Allowance",
            "Special Allowance",
            "Other Allowance",
            "Festival Allowance",
            "Overtime Amount",
            "Leave Deducted",
            "PF",
            "Gratuity",
            "Total Earning",
            "Insurance (Employee Contribution)",
            "Insurance (Total Contribution)",
            "PF*2 and Gratuity",
            "Allowable Deduction",
            "Total Deduction",
            "Taxable Salary",
            "First Slab",
            "Second Slab",
            "Third Slab",
            "Fourth Slab",
            "Fifth Slab",
            "Sixth Slab",
            "1%",
            "10%",
            "20%",
            "30%",
            "36%",
            "39%",
            "Total Tax",
            "Female Tax Credit",
            "Net Tax Payable",
            "SST As Per ERP",
            "TDS As Per ERP",
            "Total Tax Paid",
            "Advance Salary",
            "Net Salary Before Adjustment",
            "Net Adjustment",
            "Net Salary"
        ]

        start_row = 6
        start_col = 0

        for header in headers:
            sheet.write(start_row, start_col, header, format1 if start_col < 22 or start_col > 33 else format3)
            start_col += 1

        line_labels = [
                        "(BS + Allowances + OT + PF and Gratuity)",
                        "(Total Earning - Insurance - Allowable Deduction)",
                        "(SST + TDS)",
                        "(Taxable - Advance - Total Tax Paid)",
                        "(Net Salary Before Adjustment - Net Adjustment)"
                    ]

        start_col = [15, 23, 39, 41, 43]

        for col, label in zip(start_col, line_labels):
            sheet.write(5, col, label, format1)

        row = 7
        res = []
        emp = []

        for record in payroll_rep:
            if not self.company_id or record.company_id == self.company_id:
                res.append(record)

        count = 1
        for i in res:
            basic_sal = dalw = salw = oalw = lded = pf = total_sal = gra = alwded = txa = total_tax = fem_credit = fes_allow = ots_amt = sal_adj = ins = net = sst = tds = adv = totded = 0.0
            slip_count = 0
            if i.employee_id not in emp:

                for j in res:
                    if i.employee_id == j.employee_id:
                        slip_count += 1
                        for k in j.line_ids:
                            if k.code =='BASIC':
                                basic_sal += k.total
                            if k.code =='DA':
                                dalw += k.total
                            if k.code =='SALW' or k.code == 'SALLW':
                                salw += k.total
                            if k.code =='OHA':
                                oalw += k.total
                            if k.code == 'FAD':
                                fes_allow += k.total
                            if k.code =='LVAMNT':
                                lded += k.total
                            if k.code =='OT':
                                ots_amt += k.total
                            if k.code =='PA' or k.code == 'SA':
                                sal_adj += k.total
                            if k.code =='PFE':
                                pf += k.total
                            if k.code =='GRA':
                                gra += k.total
                            if k.code =='INSUR':
                                ins += k.total
                            if k.code =='TOTALS':
                                total_sal += k.total
                            if k.code =='TXA':
                                txa += k.total
                            if k.code =='NET':
                                net += k.total
                            if k.code =='SAR':
                                adv += k.total
                            if k.code =='TDOS':
                                tds += k.total
                            if k.code =='TOPS':
                                sst += k.total

                if ins > 0.0:
                    tot_ins = ins + 1400.0
                    ofc_ins = 1400.0
                else:
                    tot_ins = 0.0
                    ofc_ins = 0.0

                sheet.write(row, 0, count, format2)
                sheet.write(row, 1, str(i.employee_id.name), format2)
                sheet.write(row,2, str(slip_count), format2)

                if i.employee_id.contract_id.under_probation:
                    sheet.write(row, 3, 'Probation', format2)
                else:
                    sheet.write(row, 3, 'Permanent', format2)

                if i.employee_id.marital == 'married':
                    sheet.write(row, 4, 'Married', format2)
                else:
                    sheet.write(row, 4, 'Single', format2)

                if i.employee_id.gender == 'male':
                    sheet.write(row, 5, 'Male', format2)
                elif i.employee_id.gender == 'female':
                    sheet.write(row, 5, 'Female', format2)
                else:
                    sheet.write(row, 5, '', format2)

                if self.year_id.date_from > datetime.strptime('2021-07-16', "%Y-%m-%d").date():
                    total_sal = total_sal - lded + ots_amt

                alwded = pf + pf + gra


                values = [
                    basic_sal, dalw, salw, oalw, fes_allow, ots_amt, -lded, pf, gra, total_sal, ins, tot_ins,
                    pf+pf+gra, alwded, totded, txa-ofc_ins, sst, tds, sst+tds, adv, net + sal_adj, sal_adj, net
                ]

                start_col = 6

                for value in values:
                    sheet.write(row, start_col, value, style2)
                    if start_col == 21:
                        start_col = 36
                    start_col += 1

                if self.year_id.date_to <= datetime.strptime('2022-07-16', "%Y-%m-%d").date():

                    if i.employee_id.marital == 'married':

                        if txa > 450000 and txa <= 550000:
                            total_tax = ((450000*0.01)+((txa-450000)*0.1))
                            if i.employee_id.gender == "female":
                                fem_credit = (total_tax*10/100)
                            columns = [22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36]
                            values = [
                                        450000, txa - 450000, 0, 0, 0, 0, 450000 * 0.01, (txa - 450000) * 0.1, 0, 0, 0, 0,
                                        total_tax, fem_credit, (total_tax-fem_credit)
                                    ]

                            for col, value in zip(columns, values):
                                sheet.write(row, col, value, style2)

                        elif txa > 550000 and txa <= 750000:
                            total_tax = ((450000*0.01)+(100000*0.1)+((txa-550000)*0.2))
                            if i.employee_id.gender == "female":
                                fem_credit = (total_tax*10/100)
                            columns = [22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36]
                            values = [
                                        450000, 100000, (txa-550000), 0, 0, 0, 450000 * 0.01, (100000*0.1), ((txa-550000)*0.2), 0, 0, 0,
                                        total_tax, fem_credit, (total_tax-fem_credit)
                                    ]

                            for col, value in zip(columns, values):
                                sheet.write(row, col, value, style2)

                        elif txa > 750000 and txa <= 2000000:
                            total_tax = ((450000*0.01)+(100000*0.1)+(200000*0.2)+((txa-750000)*0.3))
                            if i.employee_id.gender == "female":
                                fem_credit = (total_tax*10/100)
                            columns = [22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36]
                            values = [
                                        450000, 100000, 200000, (txa-750000), 0, 0, 450000 * 0.01, (100000*0.1), (200000*0.2), ((txa-750000)*0.3), 0, 0,
                                        total_tax, fem_credit, (total_tax-fem_credit)
                                    ]

                            for col, value in zip(columns, values):
                                sheet.write(row, col, value, style2)

                        elif txa > 2000000:
                            total_tax = ((450000*0.01)+(100000*0.1)+(200000*0.2)+(1250000*0.3)+((txa-2000000)*0.36))
                            if i.employee_id.gender == "female":
                                fem_credit = (total_tax*10/100)
                            columns = [22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36]
                            values = [
                                        450000, 100000, 200000, 1250000, (txa-2000000), 0, 450000 * 0.01, (100000*0.1), (200000*0.2), (1250000*0.3), ((txa-2000000)*0.36), 0,
                                        total_tax, fem_credit, (total_tax-fem_credit)
                                    ]

                            for col, value in zip(columns, values):
                                sheet.write(row, col, value, style2)

                        else:
                            total_tax = (txa*0.01)
                            if i.employee_id.gender == "female":
                                fem_credit = (total_tax*10/100)
                            columns = [22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36]
                            values = [
                                        txa, 0, 0, 0, 0, 0, txa * 0.01, 0, 0, 0, 0, 0,
                                        total_tax, fem_credit, (total_tax-fem_credit)
                                    ]

                            for col, value in zip(columns, values):
                                sheet.write(row, col, value, style2)

                    elif i.employee_id.marital == 'single':

                        if txa > 400000 and txa <= 500000:
                            total_tax = ((400000*0.01)+((txa-400000)*0.1))
                            if i.employee_id.gender == "female":
                                fem_credit = (total_tax*10/100)
                            columns = [22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36]
                            values = [
                                        400000, txa - 400000, 0, 0, 0, 0, 400000 * 0.01, (txa - 400000) * 0.1, 0, 0, 0, 0,
                                        total_tax, fem_credit, (total_tax-fem_credit)
                                    ]

                            for col, value in zip(columns, values):
                                sheet.write(row, col, value, style2)

                        elif txa > 500000 and txa <= 700000:
                            total_tax = ((400000*0.01)+(100000*0.1)+((txa-500000)*0.2))
                            if i.employee_id.gender == "female":
                                fem_credit = (total_tax*10/100)
                            columns = [22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36]
                            values = [
                                        400000, 100000, (txa-500000), 0, 0, 0, 400000 * 0.01, (100000*0.1), ((txa-500000)*0.2), 0, 0, 0,
                                        total_tax, fem_credit, (total_tax-fem_credit)
                                    ]

                            for col, value in zip(columns, values):
                                sheet.write(row, col, value, style2)

                        elif txa > 700000 and txa <= 2000000:
                            total_tax = ((400000*0.01)+(100000*0.1)+(200000*0.2)+((txa-700000)*0.3))
                            if i.employee_id.gender == "female":
                                fem_credit = (total_tax*10/100)
                            columns = [22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36]
                            values = [
                                        400000, 100000, 200000, (txa-700000), 0, 0, 400000 * 0.01, (100000*0.1), (200000*0.2), ((txa-700000)*0.3), 0, 0,
                                        total_tax, fem_credit, (total_tax-fem_credit)
                                    ]

                            for col, value in zip(columns, values):
                                sheet.write(row, col, value, style2)

                        elif txa > 2000000:
                            total_tax = ((400000*0.01)+(100000*0.1)+(200000*0.2)+(1300000*0.3)+((txa-2000000)*0.36))
                            if i.employee_id.gender == "female":
                                fem_credit = (total_tax*10/100)
                            columns = [22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36]
                            values = [
                                        400000, 100000, 200000, 1300000, (txa-2000000), 0, 400000 * 0.01, (100000*0.1), (200000*0.2), (1300000*0.3), ((txa-2000000)*0.36), 0,
                                        total_tax, fem_credit, (total_tax-fem_credit)
                                    ]

                            for col, value in zip(columns, values):
                                sheet.write(row, col, value, style2)

                        else:
                            total_tax = (txa*0.01)
                            if i.employee_id.gender == "female":
                                fem_credit = (total_tax*10/100)
                            columns = [22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36]
                            values = [
                                        txa, 0, 0, 0, 0, 0, txa * 0.01, 0, 0, 0, 0, 0,
                                        total_tax, fem_credit, (total_tax-fem_credit)
                                    ]

                            for col, value in zip(columns, values):
                                sheet.write(row, col, value, style2)

                else:

                    if i.employee_id.marital == 'married':

                        if txa > 600000 and txa <= 800000:
                            total_tax = ((600000*0.01)+((txa-600000)*0.1))
                            if i.employee_id.gender == "female":
                                fem_credit = (total_tax*10/100)
                            columns = [22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36]
                            values = [
                                        600000, txa - 600000, 0, 0, 0, 0, 600000 * 0.01, (txa - 600000) * 0.1, 0, 0, 0, 0,
                                        total_tax, fem_credit, (total_tax-fem_credit)
                                    ]

                            for col, value in zip(columns, values):
                                sheet.write(row, col, value, style2)

                        elif txa > 800000 and txa <= 1100000:
                            total_tax = ((600000*0.01)+(200000*0.1)+((txa-800000)*0.2))
                            if i.employee_id.gender == "female":
                                fem_credit = (total_tax*10/100)
                            columns = [22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36]
                            values = [
                                        600000, 200000, (txa-800000), 0, 0, 0, 600000 * 0.01, (200000*0.1), ((txa-800000)*0.2), 0, 0, 0,
                                        total_tax, fem_credit, (total_tax-fem_credit)
                                    ]

                            for col, value in zip(columns, values):
                                sheet.write(row, col, value, style2)

                        elif txa > 1100000 and txa <= 2000000:
                            total_tax = ((600000*0.01)+(200000*0.1)+(300000*0.2)+((txa-1100000)*0.3))
                            if i.employee_id.gender == "female":
                                fem_credit = (total_tax*10/100)
                            columns = [22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36]
                            values = [
                                        600000, 200000, 300000, (txa-1100000), 0, 0, 600000 * 0.01, (200000*0.1), (300000*0.2), ((txa-1100000)*0.3), 0, 0,
                                        total_tax, fem_credit, (total_tax-fem_credit)
                                    ]

                            for col, value in zip(columns, values):
                                sheet.write(row, col, value, style2)

                        elif txa > 2000000:
                            total_tax = ((600000*0.01)+(200000*0.1)+(300000*0.2)+(900000*0.3)+((txa-2000000)*0.36))
                            if i.employee_id.gender == "female":
                                fem_credit = (total_tax*10/100)
                            columns = [22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36]
                            values = [
                                        600000, 200000, 300000, 900000, (txa-2000000), 0, 600000 * 0.01, (200000*0.1), (300000*0.2), (900000*0.3), ((txa-2000000)*0.36), 0,
                                        total_tax, fem_credit, (total_tax-fem_credit)
                                    ]

                            for col, value in zip(columns, values):
                                sheet.write(row, col, value, style2)

                        else:
                            total_tax = (txa*0.01)
                            if i.employee_id.gender == "female":
                                fem_credit = (total_tax*10/100)
                            columns = [22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36]
                            values = [
                                        txa, 0, 0, 0, 0, 0, txa * 0.01, 0, 0, 0, 0, 0,
                                        total_tax, fem_credit, (total_tax-fem_credit)
                                    ]

                            for col, value in zip(columns, values):
                                sheet.write(row, col, value, style2)

                    elif i.employee_id.marital == 'single':

                        if txa > 500000 and txa <= 700000:
                            total_tax = ((500000*0.01)+((txa-500000)*0.1))
                            if i.employee_id.gender == "female":
                                fem_credit = (total_tax*10/100)
                            columns = [22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36]
                            values = [
                                        500000, txa - 500000, 0, 0, 0, 0, 500000 * 0.01, (txa - 500000) * 0.1, 0, 0, 0, 0,
                                        total_tax, fem_credit, (total_tax-fem_credit)
                                    ]

                            for col, value in zip(columns, values):
                                sheet.write(row, col, value, style2)

                        elif txa > 700000 and txa <= 1000000:
                            total_tax = ((500000*0.01)+(200000*0.1)+((txa-700000)*0.2))
                            if i.employee_id.gender == "female":
                                fem_credit = (total_tax*10/100)
                            columns = [22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36]
                            values = [
                                        500000, 200000, (txa-700000), 0, 0, 0, 500000 * 0.01, (200000*0.1), ((txa-700000)*0.2), 0, 0, 0,
                                        total_tax, fem_credit, (total_tax-fem_credit)
                                    ]

                            for col, value in zip(columns, values):
                                sheet.write(row, col, value, style2)

                        elif txa > 1000000 and txa <= 2000000:
                            total_tax = ((500000*0.01)+(200000*0.1)+(300000*0.2)+((txa-1000000)*0.3))
                            if i.employee_id.gender == "female":
                                fem_credit = (total_tax*10/100)
                            columns = [22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36]
                            values = [
                                        500000, 200000, 300000, (txa-1000000), 0, 0, 500000 * 0.01, (200000*0.1), (300000*0.2), ((txa-1000000)*0.3), 0, 0,
                                        total_tax, fem_credit, (total_tax-fem_credit)
                                    ]

                            for col, value in zip(columns, values):
                                sheet.write(row, col, value, style2)

                        elif txa > 2000000:
                            total_tax = ((500000*0.01)+(200000*0.1)+(300000*0.2)+(1000000*0.3)+((txa-2000000)*0.36))
                            if i.employee_id.gender == "female":
                                fem_credit = (total_tax*10/100)
                            columns = [22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36]
                            values = [
                                        500000, 200000, 300000, 1000000, (txa-2000000), 0, 500000 * 0.01, (200000*0.1), (300000*0.2), (1000000*0.3), ((txa-2000000)*0.36), 0,
                                        total_tax, fem_credit, (total_tax-fem_credit)
                                    ]

                            for col, value in zip(columns, values):
                                sheet.write(row, col, value, style2)

                        else:
                            total_tax = (txa*0.01)
                            if i.employee_id.gender == "female":
                                fem_credit = (total_tax*10/100)
                            columns = [22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36]
                            values = [
                                        txa, 0, 0, 0, 0, 0, txa * 0.01, 0, 0, 0, 0, 0,
                                        total_tax, fem_credit, (total_tax-fem_credit)
                                    ]

                            for col, value in zip(columns, values):
                                sheet.write(row, col, value, style2)

                emp.append(i.employee_id)
                count += 1
                row += 1

        path = ('/tmp/Payroll_Excel_Report' + '.xls')
        workbook.save(path)
        file = open(path, "rb")
        file_data = file.read()
        out = base64.encodebytes(file_data)
        self.write({'state': 'get', 'file_name': out, 'invoice_data':'Payroll_Excel_Report.xls'})
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'payroll.batch.reports',
            'view_mode': 'form',
            'view_type': 'form',
            'res_id': self.id,
            'target': 'new',
            }
