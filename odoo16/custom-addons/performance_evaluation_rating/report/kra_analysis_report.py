# -*- coding: utf-8 -*-
from odoo import tools
from odoo import fields, models
import datetime

class KRAnalysisReport(models.Model):
    _name = "kra.analysis.report"
    _description = "Analysis Report"
    _auto = False

    def year_selection(self):
        year = 2020
        year_list = []
        while year != (datetime.datetime.now().year + 10):
            year_list.append((str(year), str(year)))
            year += 1
        return year_list

    month = fields.Selection([('1', 'January'), ('2', 'February'), ('3', 'March'), ('4', 'April'),
                              ('5', 'May'), ('6', 'June'), ('7', 'July'), ('8', 'August'),
                              ('9', 'September'), ('10', 'October'), ('11', 'November'), ('12', 'December')],
                             string='Month', readonly=True)
    year = fields.Selection(selection='year_selection', string='Year',default=datetime.datetime.now().year, readonly=True)
    employee_id = fields.Many2one('hr.employee', string="Employee", readonly=True)
    department_id = fields.Many2one('hr.department', string="Department", readonly=True)
    job_id = fields.Many2one('hr.job', string="Job Position", readonly=True)
    reviewer_plan = fields.Selection(string="Reviewer Plan Selection",
                                               selection=[("Month", "Monthly"),("Three-Month", "Three-Monthly"), ("Six-Month", "Six-Monthly"), ("Year", "Yearly")])
    manager_total = fields.Float(string="Manager Rating", readonly=True)
    final_score = fields.Float(string="Final Score", readonly=True)
    total_score_percent = fields.Float(string="Final Score in %", readonly=True)
    total_score_percent_point = fields.Float(string="Final Score Point", readonly=True)
    

    def _query(self, with_clause='', fields={}, groupby='', from_clause=''):
        with_ = ("WITH %s" % with_clause) if with_clause else ""

        select_ = """
            min(kqr.id) as id,
            CASE WHEN sum(CAST(kqr.manager_rating AS INTEGER)) is not null THEN sum(CAST(kqr.manager_rating AS INTEGER)) ELSE 0 END as manager_total,
            sum(CASE WHEN CAST(kqr.manager_rating AS INTEGER) is not null THEN CAST(kqr.manager_rating AS INTEGER) ELSE 0 END) as final_score,
            ke.department_id as department_id,
            ke.job_id as job_id,
            ke.reviewer_plan,
            ke.employee_id as employee_id,
            ke.month as month,
            ke.year as year,
            ke.total_score_percent as total_score_percent,
            ke.total_score_percent_point as total_score_percent_point
        """
        for field in fields.values():
            select_ += field

        from_ = """
                   kra_question_rating kqr
                   join kra_evaluation ke on (kqr.rating_id=ke.id)
                   join hr_employee emp on ke.employee_id = emp.id
                   join hr_department dept on ke.department_id = dept.id
                   join hr_job job on ke.job_id = job.id
                    %s
               """ % from_clause

        groupby_ = """
                    ke.employee_id,
                    ke.month,
                    ke.year,
                    ke.reviewer_plan,
                    ke.department_id,
                    ke.total_score_percent,
                    ke.total_score_percent_point,
                    ke.job_id %s
                """ % (groupby)

        return '%s (SELECT %s FROM %s WHERE ke.employee_id IS NOT NULL GROUP BY %s)' % (with_, select_, from_, groupby_)

    
    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute("""CREATE or REPLACE VIEW %s as (%s)""" % (self._table, self._query()))
