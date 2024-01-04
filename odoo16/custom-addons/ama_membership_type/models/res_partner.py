from odoo import fields, models, _, api


class ResPartner(models.Model):
    _inherit = 'res.partner'

    relation_id = fields.Many2one("res.partner.relation", string="Relation")
    membership_type_id = fields.Many2one('membership.type', string="Membership Type")
    parent_member_number = fields.Char("Parent Member Number", compute="compute_parent_member_number", store=True)
    previous_parent_member_number = fields.Char("Parent Member Number", compute="compute_prev_parent_member_number", store=True)
    subscription_plan = fields.Char("Subscription Plan", compute="get_subscription_plan")
    active_member = fields.Boolean(string='Active Member', store=True, compute="_get_active_member")
    subscription_stage = fields.Char(string="Subscription Status", compute="_get_subscription_stage")


    
    @api.depends('parent_id', 'parent_id.previous_member_number')
    def compute_prev_parent_member_number(self):
        for rec in self:
            if rec.parent_id and rec.parent_id.previous_member_number:
                rec.previous_parent_member_number = rec.parent_id.previous_member_number
            else:
                rec.previous_parent_member_number = False

    @api.depends('parent_id', 'parent_id.member_number')
    def compute_parent_member_number(self):
        for rec in self:
            if rec.parent_id and rec.parent_id.member_number:
                rec.parent_member_number = rec.parent_id.member_number
            else:
                rec.parent_member_number = False


    def get_subscription_plan(self):
        for rec in self:
            if rec.parent_id:
                rec.subscription_plan = rec.parent_id.subscription_plan
            else:
                if rec.membership_type_id:
                    rec.subscription_plan = rec.membership_type_id.name
                else:
                    subscription_data = self.env['sale.order'].search([('partner_id', '=', rec.id),
                                                                    ('state','not in',('cancel','sale','done')),
                                                                    ('is_subscription', '=', 'True')],limit=1)
                    if subscription_data:
                        rec.subscription_plan = subscription_data.sale_order_template_id.name
                    else:
                        rec.subscription_plan = False
    
    @api.depends('sale_order_ids.stage_id')
    def _get_active_member(self):
        for rec in self:
            in_progress = self.env['sale.order.stage'].search([('category','=','progress')],limit=1)
            domain = [
                ('partner_id','=',rec.id),
                ('is_subscription','=',True),
                ('stage_id','=',in_progress.id)
            ]
            active = self.env['sale.order'].search_count(domain)
            if active > 0:
                rec.active_member = True
                if rec.child_ids and rec.membership_type_id.member_count != 'one':
                    for child in rec.child_ids:
                        child.active_member = True
            else:
                rec.active_member = False
                if rec.child_ids:
                    for child in rec.child_ids:
                        child.active_member = False
    
    # @api.onchange('membership_type_id')
    # def onchange_membership_type(self):
    #     for rec in self:
    #         if rec.membership_type_id:
    #             account_id = self.env['account.account'].sudo().search([('membership_type_id', '=', rec.membership_type_id.id)], limit=1)
    #             if account_id:
    #                 rec.property_account_receivable_id = account_id.id
    #                 rec.property_account_payable_id = account_id.id
                
    #             if 'TCD' in rec.membership_type_id.name:
    #                 rec.tax_id = self.env['account.tax'].search([('name','ilike', 'TCD')], limit=1).id 

    def _get_subscription_stage(self):
        for rec in self:
            domain = []
            if rec.parent_id:
                domain = [
                    ('partner_id','=',rec.parent_id.id),
                    ('is_subscription','=',True)
                ]
            else:
                domain = [
                    ('partner_id','=',rec.id),
                    ('is_subscription','=',True)
                ]
            subscription_id = self.env['sale.order'].search(domain, order='id DESC',limit=1)
            if rec.active_member:
                rec.subscription_stage =  subscription_id.stage_id.name
            else:
                rec.subscription_stage =  False
