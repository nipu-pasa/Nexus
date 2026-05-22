from odoo import fields, models, api, _
from odoo.exceptions import ValidationError
from datetime import timedelta


class AccountAnalyticLine(models.Model):
    _inherit = 'account.analytic.line'

    overtime_id = fields.Many2one('hr.overtime', 'Overtime', index=True)

    @api.constrains('date')
    def analytic_date_validate(self):
        for rec in self:
            if rec.date and not rec.overtime_id and not rec.env.user.has_group('backdate_project_analytic_contraint.analytic_date_group_manager'):
                today = fields.Date.today()
                day_before = today - timedelta(days=4)
                day_before_saturday = today - timedelta(days=5)
                request_date = rec.date

                if rec.task_id.name != 'Time Off':
                    if request_date >= today + timedelta(days=1):
                        raise ValidationError(_('Cannot select a future date. Please choose the date correctly.'))
                    elif today.strftime('%A') == 'Sunday' and request_date <= day_before_saturday:
                        raise ValidationError(_('Only allowed 2 days before the current date. Please choose the date correctly.'))
                    elif today.strftime('%A') != 'Sunday' and request_date <= day_before:
                        raise ValidationError(_('Only allowed 1 day before the current date. Please choose the date correctly.'))