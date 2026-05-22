# -*- coding: utf-8 -*-
from datetime import date

from odoo import fields, models, _
from odoo.exceptions import ValidationError

# ToDO remove this model
class AttenReporting(models.TransientModel):
    _name = 'atten.reporting'
    _description = 'Atten Reporting'


# ToDO remove this model
class AttenReportingFnl(models.TransientModel):
    _name = 'atten.reporting.fnl'
    _description = 'Atten Reporting Report'


class AttenReportingReport(models.TransientModel):
    """ Wizard for Device Attendance Report """
    _name = 'device.attendance.report'
    _description = 'Device Attendance Report Wizard'

    from_date = fields.Date('From Date', help="Starting date for report")
    to_date = fields.Date('To Date', help="Ending date for report")
    report_type_selection = fields.Selection([('daily', 'Daily')],
                                             default='daily')
    device_user_ids = fields.Many2many('device.users', string='Device Users',
                                       help='Name of Device Users')
    show_all = fields.Boolean(string="Show All?", default=False)

    def action_print_xlsx(self):
        """
        Returns report action for the XLSX Attendance report
        Raises: ValidationError: if From Date > To Date
        Raises: ValidationError: if there is no attendance records
        Returns:
            dict:  the XLSX report action
        """
        if not self.from_date:
            self.from_date = date.today()
        # if not self.to_date:
        self.to_date = self.from_date
        if self.from_date > self.to_date:
            raise ValidationError(_('From Date must be earlier than To Date.'))
        if self.from_date and self.to_date:
            datas = {
                'res_id': self.id
            }
            return self.env.ref('hr_pyzk.report_attendance_xlsx').report_action(self, data=datas)
