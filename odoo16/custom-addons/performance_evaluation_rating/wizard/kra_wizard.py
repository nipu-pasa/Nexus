# -*- coding: utf-8 -*-

from odoo import models,fields,api,_
from datetime import date
import datetime

class kraevaluationwizard(models.Model):
    _name = 'kra.evaluation.wiz'
    _description = 'KRA Evaluation Wizard for Report'

    def get_years(self):
        year_list = []
        for i in range(2020, 2050):
            year_list.append((i, str(i)))
        return year_list

    department_ids = fields.Many2many('hr.department', string="Department")
    job_ids = fields.Many2many('hr.job', string="Job Position")
    employee_ids = fields.Many2many('hr.employee', string="Employee")
    reviewer_plan = fields.Selection(string="Reviewer Plan Selection",
                                               selection=[("Month", "Monthly"),("Three-Month", "Three-Monthly"), ("Six-Month", "Six-Monthly"), ("Year", "Yearly")],
                                               default='Month',  required=True)
    month = fields.Selection([('January', 'January'), ('February', 'February'), ('March', 'March'), ('April', 'April'),
                              ('May', 'May'), ('June', 'June'), ('July', 'July'), ('August', 'August'),
                              ('September', 'September'), ('October', 'October'), ('November', 'November'), ('December', 'December')],
                             string='Month',default=date.today().strftime('%B'), required=True)
    year = fields.Selection(selection='get_years', string='Year',default=datetime.datetime.now().year, required=True)
    select_report = fields.Selection([("detail", "Evaluation Detail"),("summary","Evaluation Summary")], string='View By', default="summary")

    
    def action_print(self):
        datas = {
            'id': self.id
        }
        return self.env.ref('performance_evaluation_rating.kra_evaluation_wiz_report').report_action(self, data=datas)
