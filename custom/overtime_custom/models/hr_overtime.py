from odoo import api, fields, models, _
from odoo.exceptions import ValidationError # type: ignore


class HrOvertime(models.Model):
    _inherit = "hr.overtime"


    task_id = fields.Many2one('project.task', required=False)

    date = fields.Date(
        string="Date",
        default=fields.Date.context_today,
    )

    total_hour = fields.Float(
        string="Total Hours",
        compute="_compute_total_hour",
        store=True,
    )

    def action_approve(self):
        for record in self:
        
            responsible = record.employee_id.sudo().department_id.overtime_second_approver
            if not self.env.user.has_group('hr.group_hr_manager') or not responsible == self.env.user:
                raise ValidationError("Only HR Manager or Overtime Responsible can Approve.")

            record.activity_feedback(['mail.mail_activity_data_todo'])
            record.sudo().write({'state': 'approved'})
        return True

   
    @api.depends('timesheet_ids.unit_amount')
    def _compute_total_hour(self):
        for rec in self:
            rec.total_hour = sum(rec.timesheet_ids.mapped('unit_amount') or [])