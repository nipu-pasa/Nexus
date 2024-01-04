from odoo import fields, models, _, api
from dateutil.relativedelta import relativedelta
import logging
from dateutil.relativedelta import relativedelta
from psycopg2.extensions import TransactionRollbackError
from odoo.exceptions import UserError, ValidationError
from odoo.tools import config
from odoo.tools.date_utils import get_timedelta
from datetime import datetime

_logger = logging.getLogger(__name__)



class SaleOrder(models.Model):
    _inherit = "sale.order"


    member_number = fields.Char(string="Member Number",related="partner_id.member_number")
    hold_until_date = fields.Date(string="Hold Until Date")
    change_plan = fields.Boolean(string="Change Plan")
    hide_hold_unhold = fields.Boolean(string="Hide Hold & Unhold Button")
    reject_btn_off = fields.Boolean(string="Reject Button Visibility")

    @api.model_create_multi
    def default_get(self,fields):
        res = super(SaleOrder, self).default_get(fields)
       
        recurrence = self.env['sale.temporal.recurrence'].search([('name','=','Monthly')])
        if recurrence:
            res.update({
                'recurrence_id' : recurrence.id,
            })
        return res



    @api.depends('is_subscription', 'state', 'start_date', 'subscription_management')
    def _compute_next_invoice_date(self):
        for so in self:
            if not so.is_subscription and not so.subscription_management == 'upsell':
                so.next_invoice_date = False
                continue
            elif not so.next_invoice_date and so.state == 'sale':
                # Define a default next invoice date.
                # It is increased manually by _update_next_invoice_date when necessary
                start_date = (so.start_date + relativedelta(day=31)) if so.start_date else False
                current_today = fields.Date.today() + relativedelta(day=31)
                so.next_invoice_date = start_date if start_date else current_today


    # **************[Confirm Button Action]*******************
    def action_confirm(self):
        
        # Member Number Validation
        # if not self.member_number and self.sale_order_template_id:
        #         raise ValidationError(_("Member Number should not be empty."))

        # Validation For Active Subscription
        if self.sale_order_template_id:
            in_progress = self.env['sale.order.stage'].search([('category','=','progress')],limit=1)
            domain= [
                ('partner_id','=',self.partner_id.id),
                ('is_subscription','=',True),
                ('stage_id','=',in_progress.id)
            ]
            active = self.env['sale.order'].search(domain)
            if active:
                raise ValidationError(_("Member has already a active subscription."))
        
        res = super().action_confirm()


        # Start Date Of Subcription To Member
        if self.start_date:
            self.partner_id.write({
                'start_date':self.start_date
            })
        else:
            self.partner_id.write({
                'start_date':fields.Date.today()
            })

        # Credit Limit
        limit = self.sale_order_template_id.credit_limit
        deposit = self.sale_order_template_id.deposit_fee
        membership_type = self.sale_order_template_id.membership_type_id
        if limit > 0.0:
            self.partner_id.write({
                'credit_check':True,
                'credit_amount_limit':limit,
            })
        if deposit > 0.0:
            self.partner_id.write({
                'amount_deposit':deposit,
            })

        # Membership type and Tax
        if membership_type:
            account_id = self.env['account.account'].sudo().search([('membership_type_id', '=', membership_type.id)], limit=1)
            self.partner_id.write({
                'membership_type_id':membership_type.id,
            })
            if self.partner_id.child_ids:
                for child in self.partner_id.child_ids:
                    child.write({
                    'membership_type_id':membership_type.id,
                })
            if account_id:
                self.partner_id.write({
                'property_account_receivable_id':account_id.id,
                'property_account_payable_id':account_id.id
            })
        else:
            self.partner_id.write({
                'membership_type_id':False,
            })

        if membership_type.tax_id:
            self.partner_id.write({
                'tax_id':membership_type.tax_id.id,
            })
        else:
            self.partner_id.write({
                'tax_id':False,
            })

        # Assigning Membership Number
        member_conf = self.env['member.number.configuration'].search([],limit=1)
        if member_conf and self.sale_order_template_id:
            if not self.partner_id.member_number:
                self.partner_id.write({
                    'member_number':member_conf.next_number
                })
                member_conf.next_number = member_conf.next_number + 1

        # Activate Child As member
        if self.partner_id.child_ids:
            for child in self.partner_id.child_ids:
                child.write({
                'membership_state':'free',
            })

        return res
    
    # ********************[On Change Plan]**********************************
    @api.onchange('sale_order_template_id','start_date')
    def _onchange_sale_order_template_id(self):
        sale_order_template = self.sale_order_template_id.with_context(lang=self.partner_id.lang)

        order_lines_data = [fields.Command.clear()]
        order_lines_data += [
            fields.Command.create(line._prepare_order_line_values())
            for line in sale_order_template.sale_order_template_line_ids
        ]
        self.order_line = order_lines_data
        option_lines_data = [fields.Command.clear()]
        option_lines_data += [
            fields.Command.create(option._prepare_option_line_values())
            for option in sale_order_template.sale_order_template_option_ids
        ]
        self.sale_order_option_ids = option_lines_data

    # ***************************[Pass Value To Invoice]*********************
    def _prepare_invoice(self,):
        invoice_vals = super(SaleOrder, self)._prepare_invoice()
        invoice_vals.update({
            'sale_order_template_id': self.sale_order_template_id.id if self.is_subscription else False,
        })
        return invoice_vals
    
    # *****************[Unhold Button Action]***************************
    def unhold(self):
        current_today = fields.Date.today() + relativedelta(day=31)
        in_progress = self.env['sale.order.stage'].search([('category','=','progress')],limit=1)
        self.update({
            'hold_until_date' : False,
            'next_invoice_date':current_today,
            'stage_id':in_progress.id,
            'hide_hold_unhold' : False
        })

    # ******************[Cancel Button Action]********************
    # def action_cancel(self):
    #     res = super(SaleOrder, self).action_cancel()
    #     if self.is_subscription:
    #         cancelled = self.env['sale.order.stage'].search([('category','=','closed'),
    #                                                             ('name','=','Cancelled')],limit=1)
    #         if cancelled:
    #             self.update({
    #             'stage_id':cancelled.id,
    #             })
    #             self.partner_id.update({
    #             'active':False,
    #             })
    #             for child in self.partner_id.child_ids:
    #                 child.update({
    #                     'active':False, 
    #                 })
    #         else:
    #             raise ValidationError(_("Cancelled stage is not define."))
    #     return res
    
    # ***************[Reject Button Action]**********************
    def action_reject(self):
        if self.is_subscription:
            rejected_stg = self.env['sale.order.stage'].search([('category','=','reject')],limit=1)
            if rejected_stg:
                self.action_cancel()
                self.update({
                'stage_id':rejected_stg.id,
                })
                self.partner_id.update({
                'active':False,
                })
                for child in self.partner_id.child_ids:
                    child.update({
                        'active':False, 
                    })
                self.reject_btn_off = True
            else:
                raise ValidationError(_("Rejected stage is not define."))
            
    # ***************[Reject Button Action]**********************
    def action_draft(self):
        res = super(SaleOrder, self).action_draft()
        if self.is_subscription:
            draft_stage = self.env['sale.order.stage'].search([('category','=','draft')],limit=1)
            return self.write({
                'stage_id':draft_stage.id,
            })
        return res
    
    # ***************[Set To Draft]**********************
    def action_set_to_open(self):
        self.action_draft()
    
    # **********************[Create Method]*********************
    @api.model_create_multi
    def create(self, vals_list):
        open = self.env['sale.order.stage'].search([('category','=','draft')],limit=1)
        for lst in vals_list:
            domain= [
                ('partner_id','=',lst['partner_id']),
                ('is_subscription','=',True),
                ('stage_id','=',open.id)
            ]
            open_application = self.env['sale.order'].search(domain)
            if open_application:
                raise ValidationError(_("Member has already a Open Application."))
        return super(SaleOrder, self).create(vals_list)

    # ***************[Set To Active Button]**********************
    def revert_subscription_close(self):
        stages_closed = self.env['sale.order.stage'].search([('category', '=', 'progress')],limit=1)
        for rec in self:
            partner_id = rec.partner_id
            partner_id.update({
                'member_number':partner_id.previous_member_number,
                'previous_member_number': False,
                'active':True,
                'closing_date': False
            })

            childs = self.env['res.partner'].search([('parent_id','=',partner_id.id),('active','=', False)])
            
            for child in childs:
                child.update({
                    'active':True,
                })

            rec.update({
                'to_renew': False,
                'stage_id': stages_closed.id,
                'end_date':False
            })
    
