from odoo import models,fields,api
from odoo.exceptions import ValidationError
import logging
_logger = logging.getLogger(__name__)


class Partner(models.Model):
    """ @inherit contacts @model to make email field unique"""

    _inherit = ["res.partner"]
    open_members = fields.Boolean(string='open Member', store=True, compute="_get_open_member")
    closed_members = fields.Boolean(string='closed Member', store=True, compute="_get_closed_member")
    hold_members=fields.Boolean(string='hold Member', store=True, compute="_get_hold_member")
    rejected_members=fields.Boolean(string='rejected Member', store=True, compute="_get_rejected_member")


    @api.depends('sale_order_ids.stage_id')
    def _get_open_member(self):
        for rec in self:
            in_progress = self.env['sale.order.stage'].search([('category','=','draft')],limit=1)
            domain = [
                ('partner_id','=',rec.id),
                ('is_subscription','=',True),
                ('stage_id','=',in_progress.id)
            ]
            active = self.env['sale.order'].search_count(domain)
            if active > 0:
                rec.open_members = True
                if rec.child_ids and rec.membership_type_id.member_count != 'one':
                    for child in rec.child_ids:
                        child.open_members = True
            else:
                rec.open_members = False
                if rec.child_ids:
                    for child in rec.child_ids:
                        child.open_members = False

    @api.depends('sale_order_ids.stage_id')
    def _get_closed_member(self):
        for rec in self:
            in_progress = self.env['sale.order.stage'].search([('category','=','closed')],limit=1)
            domain = [
                ('partner_id','=',rec.id),
                ('is_subscription','=',True),
                ('stage_id','=',in_progress.id)
            ]
            active = self.env['sale.order'].search_count(domain)
            if active > 0:
                rec.closed_members = True
                if rec.child_ids and rec.membership_type_id.member_count != 'one':
                    for child in rec.child_ids:
                        child.closed_members = True
            else:
                rec.closed_members = False
                if rec.child_ids:
                    for child in rec.child_ids:
                        child.closed_members = False
    
    @api.depends('sale_order_ids.stage_id')
    def _get_hold_member(self):
        for rec in self:
            in_progress = self.env['sale.order.stage'].search([('category','=','paused')],limit=1)
            domain = [
                ('partner_id','=',rec.id),
                ('is_subscription','=',True),
                ('stage_id','=',in_progress.id)
            ]
            active = self.env['sale.order'].search_count(domain)
            if active > 0:
                rec.hold_members = True
                if rec.child_ids and rec.membership_type_id.member_count != 'one':
                    for child in rec.child_ids:
                        child.hold_members = True
            else:
                rec.hold_members = False
                if rec.child_ids:
                    for child in rec.child_ids:
                        child.hold_members = False
                
    @api.depends('sale_order_ids.stage_id')
    def _get_rejected_member(self):
        for rec in self:
            in_progress = self.env['sale.order.stage'].search([('category','=','reject')],limit=1)
            domain = [
                ('partner_id','=',rec.id),
                ('is_subscription','=',True),
                ('stage_id','=',in_progress.id)
            ]
            active = self.env['sale.order'].search_count(domain)
            if active > 0:
                rec.rejected_members = True
                if rec.child_ids and rec.membership_type_id.member_count != 'one':
                    for child in rec.child_ids:
                        child.rejected_members = True
            else:
                rec.rejected_members = False
                if rec.child_ids:
                    for child in rec.child_ids:
                        child.rejected_members = False

    @api.constrains('email')
    def _check_email(self):
        for rec in self:
            if rec.email:
                test = self.env['res.partner'].search([('email', '=', rec.email)])
                if len(test) > 1:
                    raise ValidationError("Email must be Unique")