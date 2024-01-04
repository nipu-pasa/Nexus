from odoo import models,fields,api,_
from datetime import date
import logging
_logger = logging.getLogger(__name__)


class MailActivity(models.Model):
    _inherit = "mail.activity"
    def action_close_dialog(self):
            mail_vals=[]
            mail_activity_id = self.res_id
           
           

           
            result = super(MailActivity, self).action_close_dialog()
            lead_opportunity = self.env['crm.lead'].search([('id', '=', mail_activity_id)],limit=1)
           
            lead_opportunity_customer=lead_opportunity.partner_id.name
            lead_opportunity_phone_no=lead_opportunity.mobile_crm
            lead_opportunity_product=lead_opportunity.generated_enquiry.name
            lead_opportunity_model=lead_opportunity.generated_enquiry.default_code
            crm_team_member=self.env['crm.lead'].search([('id','=',lead_opportunity.user_id.id)])
            crm_team_member2=self.env['crm.team.member'].search([('user_id.id','=',lead_opportunity.user_id.id)])
    
            # Append values to mail_vals
            mail_vals.append({
                        'member_id':lead_opportunity.id,
                        'member_id_2':crm_team_member2.id,
                        'activity_type_id': self.activity_type_id.id,
                        'customer_name':lead_opportunity_customer,
                        'date_deadline':self.date_deadline,
                        'phone_no': lead_opportunity_phone_no,
                        'product': lead_opportunity_product,
                        'model':lead_opportunity_model,
                        'qty': lead_opportunity.ward_no,
                        'stage':'in progress',
                        'comments': self.note,
            })
            new_follow_up = self.env['crm.sale.follow.up'].create(mail_vals)
            

    def action_done(self):
            
            mail_vals=[]
            mail_activity_id = self.res_id
           
            _logger.info("================================%s===============================",mail_activity_id)


                     
            lead_opportunity = self.env['crm.lead'].search([('id', '=', mail_activity_id)],limit=1)
            _logger.info("====================%s=======================",lead_opportunity)
            lead_opportunity_customer=lead_opportunity.partner_id.name
            _logger.info("====================%s=======================",lead_opportunity_customer)
            lead_opportunity_phone_no=lead_opportunity.mobile_crm
            _logger.info("====================%s=======================",lead_opportunity_phone_no)
            lead_opportunity_product=lead_opportunity.generated_enquiry.name
            _logger.info("====================%s=======================",lead_opportunity_product)
            lead_opportunity_model=lead_opportunity.generated_enquiry.default_code
            _logger.info("====================%s=======================",lead_opportunity_model)
            # _logger.info("Lead Opportunity: %s", lead_opportunity_user)
            # lead_name=lead_opportunity_user.name
            crm_team_member=self.env['crm.lead'].search([('id','=',lead_opportunity.user_id.id)])
            _logger.info("====================%s=======================",lead_opportunity)
            crm_team_member2=self.env['crm.team.member'].search([('user_id.id','=',lead_opportunity.user_id.id)])
            _logger.info("====================%s=======================",lead_opportunity)
    
            # Append values to mail_vals
            mail_vals.append({
                        'member_id':lead_opportunity.id,
                        'member_id_2':crm_team_member2.id,
                        'activity_type_id': self.activity_type_id.id,
                        'customer_name':lead_opportunity_customer,
                        'date_deadline':self.date_deadline,
                        'phone_no': lead_opportunity_phone_no,
                        'product': lead_opportunity_product,
                        'model':lead_opportunity_model,
                        'qty': lead_opportunity.ward_no,
                        'stage':'done',
                        'comments': self.note,
            })
            new_follow_up = self.env['crm.sale.follow.up'].create(mail_vals)
            result = super(MailActivity, self).action_done() 
            

    def action_done_schedule_next(self):
            mail_vals=[]
            mail_activity_id = self.res_id
           
            _logger.info("================================%s===============================",mail_activity_id)

           
            result = super(MailActivity, self).action_done_schedule_next()
            lead_opportunity = self.env['crm.lead'].search([('id', '=', mail_activity_id)],limit=1)
            _logger.info("====================%s=======================",lead_opportunity)
            lead_opportunity_customer=lead_opportunity.partner_id.name
            lead_opportunity_phone_no=lead_opportunity.mobile_crm
            lead_opportunity_product=lead_opportunity.generated_enquiry.name
            lead_opportunity_model=lead_opportunity.generated_enquiry.default_code
            # _logger.info("Lead Opportunity: %s", lead_opportunity_user)
            # lead_name=lead_opportunity_user.name
            crm_team_member=self.env['crm.lead'].search([('id','=',lead_opportunity.user_id.id)])
            crm_team_member2=self.env['crm.team.member'].search([('user_id.id','=',lead_opportunity.user_id.id)])
    
            # Append values to mail_vals
            mail_vals.append({
                        'member_id':lead_opportunity.id,
                        'member_id_2':crm_team_member2.id,
                        'activity_type_id': self.activity_type_id.id,
                        'customer_name':lead_opportunity_customer,
                        'date_deadline':self.date_deadline,
                        'phone_no': lead_opportunity_phone_no,
                        'product': lead_opportunity_product,
                        'model':lead_opportunity_model,
                        'qty': lead_opportunity.ward_no,
                        'stage':'in progress',
                        'comments': self.note,
            })
            new_follow_up = self.env['crm.sale.follow.up'].create(mail_vals)
            result = super(MailActivity, self).action_done()
      
        
 
class CrmTeamMember(models.Model):
    _inherit='crm.team.member'
    
    crm_activities_ids=fields.One2many('crm.sale.follow.up','member_id_2')

    def start_day_send_email(self):
        mail_template = self.env.ref("crm_follow_up.start_day_mail_template")
        today = date.today()

        for member in self.env['crm.team.member'].search([]):
            activities_to_notify = member.crm_activities_ids.filtered(
                lambda r: r.stage == 'in progress' and r.date_deadline == today
            )

            if activities_to_notify:
                _logger.info("Sending email to %s", member.name)
                mail_template.with_context(activity_ids=activities_to_notify.ids).send_mail(member.id)

    def end_day_send_email(self):
        mail_template = self.env.ref("crm_follow_up.end_day_mail_template")
        today = date.today()

        for member in self.env['crm.team.member'].search([]):
            activities_to_notify = member.crm_activities_ids.filtered(
                lambda r: r.stage == 'done' and r.date_deadline == today
            )

            if activities_to_notify:
                _logger.info("Sending email to %s", member.name)
                mail_template.with_context(activity_ids=activities_to_notify.ids).send_mail(member.id)

class CrmSaleFollowUp(models.Model):
    _name="crm.sale.follow.up"
    _description="Crm Sale Follow Up"

    activity_type_id=fields.Many2one('mail.activity.type',string='Activity Type')
    date_deadline=fields.Date(string="Due Date")
    customer_name=fields.Char(string='Customer Name')
    phone_no=fields.Char(string='Phone No')
    product=fields.Char(string='Product')
    model=fields.Char(string="Model")
    qty=fields.Integer(string="QTY")
    comments=fields.Html('Comments', sanitize_style=True)
    # user_id=fields.Many2one('res.users',string="Assigned to")
    # note = fields.Html('Note', sanitize_style=True)
    stage = fields.Selection([('in progress','In-Progress'),('done','Done')],string="Stage")
    # opportunity=fields.Char(string="Opportunity")
    member_id = fields.Many2one('crm.lead', string="Appointment")
    member_id_2=fields.Many2one('crm.team.member', string="Appointment")

 
class CrmLead(models.Model):
    _inherit='crm.lead'
    
    crm_ids=fields.One2many('crm.sale.follow.up','member_id')

           
        


  

       


 

    


    
       
