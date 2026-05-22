from odoo import fields, models, api, _
from odoo.exceptions import ValidationError

# To Remove
class PayrollPeriod(models.Model):
    _name = 'payroll.period'

    name = fields.Char('Name', required=True)
    start_date = fields.Date('Start Date', required=True)
    end_date = fields.Date('End Date', required=True)
    total_days = fields.Integer(compute='_compute_duration', string="Total Days", store=True)
    fiscal_year = fields.Char(required=True)

    @api.depends('start_date', 'end_date')
    def _compute_duration(self):
        for rec in self:
            if rec.start_date and rec.end_date:
                rec.total_days = (rec.end_date - rec.start_date).days + 1

    @api.onchange('start_date', 'end_date')
    def onchange_date(self):
        for rec in self:
            if rec.start_date and rec.end_date:
                period_ids = self.env['payroll.period'].sudo().search(
                    [('start_date', '=', rec.start_date), ('end_date', '=', rec.end_date)])
                if period_ids:
                    raise ValidationError(
                        _('A payroll period already exists for this date range.'))
