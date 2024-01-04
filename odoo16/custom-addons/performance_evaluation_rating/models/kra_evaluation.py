from odoo import models, fields, api, _
from odoo.exceptions import Warning, UserError
import datetime
from datetime import date
import logging
_logger = logging.getLogger(__name__)


class kraevaluation(models.Model):
    _name = 'kra.evaluation'
    _inherit = ['mail.thread']
    _rec_name = 'employee_id'

    def year_selection(self):
        year_list = []
        for i in range(2020, 2050):
            year_list.append((i, str(i)))
        return year_list

    month = fields.Selection([('January', 'January'), ('February', 'February'), ('March', 'March'), ('April', 'April'),
                              ('May', 'May'), ('June', 'June'), ('July', 'July'), ('August', 'August'),
                              ('September', 'September'), ('October', 'October'), ('November', 'November'), ('December', 'December')],
                             string='Month',default=date.today().strftime('%B'), store=True)
    year  = fields.Char(string="Year", default=str(datetime.datetime.now().year))
    employee_id = fields.Many2one('hr.employee', string="Employee", required=True)
    reviewer_id = fields.Many2one('hr.employee', string="Consulted with:")
    job_id = fields.Many2one(related='employee_id.job_id', string="Job Position",store=True)
    department_id = fields.Many2one(related='employee_id.department_id', string="Department",store=True)
    reviewer_plan = fields.Selection(string="Reviewer Plan", selection=[("Month", "Monthly"),("Three-Month", "Three-Monthly"),("Six-Month", "Six-Monthly"), ("Year", "Yearly")], default='Month')
    kra_template_id = fields.Many2one('kra.template', string="Template", readonly=False)
    state = fields.Selection([('submit','Waiting For Approval'),
                             ('done', 'Approved'),('cancel','cancelled')], string='Status',
                             required=True, readonly=False, copy=False, default='submit',track_visibility='onchange')
    double_validation = fields.Boolean(string="Double Validation" ,readonly=False, default=False)
    internal_msg = fields.Boolean(string="Internal Message" ,readonly=False, default=True)
    que_rating_ids = fields.One2many('kra.question.rating', 'rating_id', string="Questions Rating")
    current_user_id = fields.Boolean(compute="change_reviewer_id")
    current_user = fields.Boolean(compute="compute_user_id")
    hr_manager_user_ids = fields.Many2many('res.users', compute="hr_manager_user_ids_get")
    total_score_percent = fields.Float(string="Total Score Percent",compute="get_total_score_count",store=True)
    total_score_percent_point = fields.Float(string="Total Score Percent Point",compute="get_total_score_count",store=True)
    hire_date = fields.Date('hr.employee',related='employee_id.service_hire_date')
    supervisors_cmt = fields.Text(string="Supervisors Comments,if any")
    monthly_target = fields.Float(string="Monthly Target")
    achieved_target = fields.Float(string="Achieved Target")
    manager_comment_1 = fields.Text(string="Senior/Project Manager's Comment")
    manager_comment_2 = fields.Text(string="HR Manager's Comment")
    operation_manager_comment = fields.Text(string="Operation Manager's Comment")
    
    @api.depends('que_rating_ids')
    def get_total_score_count(self):

        for rec in self:
            total_line_count = 0
            total_score_count = 0
            for line in rec.que_rating_ids:
                
                if not (line.display_type == 'line_section' or line.display_type == 'line_note'):
                    total_line_count += 1
                    per_line_score_total = (int(line.manager_rating))
                    total_score_count += per_line_score_total  
            if total_line_count > 0:
                rec.total_score_percent = (total_score_count/(total_line_count * 5)) * 100
                if rec.total_score_percent >= 1 and rec.total_score_percent <=20:
                    rec.total_score_percent_point = 1
                elif rec.total_score_percent >= 21 and rec.total_score_percent <=40:
                    rec.total_score_percent_point = 2
                elif rec.total_score_percent >= 41 and rec.total_score_percent <=60:
                    rec.total_score_percent_point = 3
                elif rec.total_score_percent >= 61 and rec.total_score_percent <=80:
                    rec.total_score_percent_point = 4 
                elif rec.total_score_percent >= 81 and not rec.total_score_percent != 0:
                        rec.total_score_percent_point = 5
            else:
                rec.total_score_percent = 0
                rec.total_score_percent_point = 0
                

    managr_id = fields.Many2one('res.users', related="employee_id.parent_id.user_id")

    def hr_manager_user_ids_get(self):
        self.ensure_one()
        for each in self:
            hr_group_ids = self.env.ref('performance_evaluation_rating.employee_head_department_manager').users.ids
            each.hr_manager_user_ids = [(6, 0, hr_group_ids)]
    
    def change_reviewer_id(self):
        self.ensure_one()
        for each in self:
            if each.reviewer_id.user_id.id == self._uid:
                each.current_user_id = True
            elif self.env.user.has_group('performance_evaluation_rating.employee_head_department_manager'):
                each.current_user_id = True
            else:
                each.current_user_id = False

    def compute_user_id(self):
        self.ensure_one()
        current_user = self.env['res.users'].search([('id','=',self.env.user.id)]) 
        if self.employee_id.user_id == current_user:
            self.current_user = True
        else:
            self.current_user = False

    def unlink(self):
        for rec in self:
            if rec.state != 'cancel':
                raise UserError(_('You cannot delete record in %s state! Cancel it first!' % (rec.state)))
        return super(kraevaluation, self).unlink()
                
    @api.model
    def check_user_group(self, group_name):
        has_group = self.env.user.has_group(group_name)
        return has_group

    @api.onchange('department_id', 'job_id')
    def _onchange_job_id(self):
        if self.department_id and self.job_id:
            template_id = self.env['kra.template'].search([('job_id', '=', self.job_id.id), ('department_id', '=', self.department_id.id),('is_active', '=', True)])
            if template_id:
                self.kra_template_id = template_id
            else:
                raise UserError(_('Please configure KRA tempalte for "%s" job position of "%s" department' % (self.job_id.name, self.department_id.name)))

    @api.model
    def default_get(self, fields_list):
        res = super(kraevaluation, self).default_get(fields_list)
        template_id = self.env['kra.template'].search([])
        if not template_id:
            raise UserError(_('Please configure KRA template'))
        return res

    @api.onchange('kra_template_id')
    def _change_kra_template(self):
        i = []
        if self.state == 'submit':
            for item in self.que_rating_ids:
                questions_ids = self.kra_template_id.questions_ids.filtered(lambda l: l.sequence == item.sequence if l.sequence else l.name == item.name and l.description == item.description and l.display_type == item.display_type)
                if not questions_ids:
                    self.que_rating_ids = [(2, item.id, _)]
            for item in self.kra_template_id.questions_ids:
                ques_rat_id = self.que_rating_ids.filtered(lambda l: l.sequence == item.sequence if l.sequence else l.name == item.name and l.description == item.description and l.display_type == item.display_type)
                if not ques_rat_id:
                    i.append((0, 0, {
                                    'sequence': item.sequence,
                                    'name': item.name,
                                    'description': item.description,
                                    'display_type': item.display_type
                                    }))
                else:
                    ques_rat_id['name'] = item.name
                    ques_rat_id['description'] = item.description
                    ques_rat_id['display_type'] = item.display_type
                    ques_rat_id['sequence'] = item.sequence

            self.que_rating_ids = i
    
    def action_first_approval(self):
        current_user = self.env['res.users'].search([('id','=',self.env.user.id)]) 
        if self.employee_id.user_id == current_user:
            raise UserError(_('Cannot approve own evaluation!'))
        else:
            self.state = 'done'

    def action_kra_eval_cancel(self):
        self.state = 'cancel'

    def action_kra_eval_draft(self):
        self.state = 'submit'

    @api.model
    def find_evaluation(self,rec_id):
        return [self.browse(rec_id[0]).read(), self.browse(rec_id[0]).reviewer_id.user_id.id]


class kraquestionsrating(models.Model):
    _name = 'kra.question.rating'
    _description = 'KRA Questions Rating'

    rating_id = fields.Many2one('kra.evaluation', string="Questions Rating")
    name = fields.Char(string="Questions")
    sequence = fields.Char(string='S.N.')
    manager_rating = fields.Selection([('0','0'),('1','1'),('2','2'),('3','3'),('4','4'),('5','5')], default='0', string="Manager Rating")
    manager_comment = fields.Char(string="Manager Comment")
    description = fields.Char(string="Description")
    display_type = fields.Selection([
        ('line_section', 'Section'),
        ('line_note', 'Note'),
    ], default=False, help="Technical field for UX purpose.")

    duration = fields.Char('Duration of Time Assessed')