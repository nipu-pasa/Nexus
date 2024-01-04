from odoo import models,_

class report_kra(models.AbstractModel):
    _name = 'report.performance_evaluation_rating.kra_eval'
    _description = "Print report for Evaluation"

    
    def _get_report_values(self, docids, data=None):
        report_obj = self.env['ir.actions.report']
        report = report_obj._get_report_from_name('performance_evaluation_rating.kra_eval')
        docargs = {
            'doc_ids': self.env['kra.evaluation.wiz'].browse(data['id']),
            'doc_model': report.model,
            'docs': self,
            'query': self._get_summary_data
        }
        return docargs


    def _get_summary_data(self, obj):
        if obj.select_report == 'detail':
            dict = {}
            domain = [('year', '=', obj.year),('reviewer_plan','=',obj.reviewer_plan)]
            if obj.department_ids:
                domain += [('department_id.id', 'in', obj.department_ids.ids)]
            if obj.job_ids:
                domain += [('job_id.id', 'in', obj.job_ids.ids)]
            if obj.employee_ids:
                domain += [('employee_id','in', obj.employee_ids.ids)]
            if obj.reviewer_plan == 'Month':
                domain += [('month', '=', obj.month)]
                evaluation_record = self.env['kra.evaluation'].search(domain)
            else:
                evaluation_record = self.env['kra.evaluation'].search(domain)
            for rec in evaluation_record:
                lst=[]
                for record in rec.que_rating_ids:
                    lst.append({'question': record.name,
                                  'manager_rating': record.manager_rating if record.manager_rating else '-----',
                                  })

                dict[rec.employee_id.name] = lst
            return dict
        else:
            lst = []
            domain = [('year', '=', obj.year), ('reviewer_plan', '=', obj.reviewer_plan)]
            if obj.department_ids:
                domain += [('department_id.id', 'in', obj.department_ids.ids)]
            if obj.job_ids:
                domain += [('job_id.id', 'in', obj.job_ids.ids)]
            if obj.reviewer_plan == 'Month':
                domain += [('month', '=', obj.month)]
                evaluation_record = self.env['kra.evaluation'].search(domain)
            else:
                evaluation_record = self.env['kra.evaluation'].search(domain)
            for rec in evaluation_record:
                total_self = 0
                total_manager = 0
                total_hr = 0
                for record in rec.que_rating_ids:
                    total_manager += int(record.manager_rating)
                lst.append({'name': rec.employee_id.name,
                            'manager': rec.managr_id.name,
                            'reviewer': rec.reviewer_id.name,
                            'department': rec.department_id.name,
                            'job_pos': rec.job_id.name,
                            'total_manager': total_manager,
                            })
            return lst




