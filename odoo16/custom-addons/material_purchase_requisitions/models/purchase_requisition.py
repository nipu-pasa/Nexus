# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from datetime import datetime, date
from odoo.exceptions import Warning, UserError
import logging
_logger = logging.getLogger(__name__)

class MaterialPurchaseRequisition(models.Model):
    _name = 'material.purchase.requisition'
    _description = 'Purchase Requisition'
    #_inherit = ['mail.thread', 'ir.needaction_mixin']
    _inherit = ['mail.thread', 'mail.activity.mixin', 'portal.mixin']      # odoo11
    _order = 'id desc'
    
    # @api.multi
    def unlink(self):
        for rec in self:
            if rec.state not in ('draft', 'cancel', 'reject'):
                raise UserError(_('You can not delete Purchase Requisition which is not in draft or cancelled or rejected state.'))
        return super(MaterialPurchaseRequisition, self).unlink()
    
    name = fields.Char(
        string='Number',
        # index=True,
        # readonly=1,
        readonly=True, required=True, copy=False, default='New'
    )
    state = fields.Selection([
        ('draft', 'New'),
        ('dept_confirm', 'Waiting Manager Approval'),
        ('ir_approve', 'Waiting Final Approved'),
        ('approve', 'Approved'),
        ('stock', 'Internal Request Created'),
        ('receive', 'Received'),
        ('cancel', 'Cancelled'),
        ('reject', 'Rejected')],
        default='draft',
        track_visibility='onchange',
    )
    request_date = fields.Date(
        string='Requisition Date',
        default=fields.Date.today(),
        required=True,
    )
    department_id = fields.Many2one(
        'hr.department',
        string='Department',
        required=True,
        copy=True,
    )
    employee_id = fields.Many2one(
        'hr.employee',
        string='Employee',
        default=lambda self: self.env['hr.employee'].search([('user_id', '=', self.env.uid)], limit=1),
        required=True,
        copy=True,
    )
    approve_manager_id = fields.Many2one(
        'hr.employee',
        string='Department Manager',
        readonly=False,
        copy=False,
    )
    reject_manager_id = fields.Many2one(
        'hr.employee',
        string='Department Manager Reject',
        readonly=False,
    )
    approve_employee_id = fields.Many2one(
        'hr.employee',
        string='Approved by',
        readonly=False,
        copy=False,
    )
    reject_employee_id = fields.Many2one(
        'hr.employee',
        string='Rejected by',
        readonly=False,
        copy=False,
    )
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        default=lambda self: self.env.user.company_id,
        required=True,
        copy=True,
    )
    location_id = fields.Many2one(
        'stock.location',
        string='Source Location',
        copy=True,
    )
    requisition_line_ids = fields.One2many(
        'material.purchase.requisition.line',
        'requisition_id',
        string='Purchase Requisitions Line',
        copy=True,
    )
    date_end = fields.Date(
        string='Requisition Deadline', 
        readonly=False,
        help='Last date for the product to be needed',
        copy=True,
    )
    date_done = fields.Date(
        string='Date Done', 
        readonly=False, 
        help='Date of Completion of Purchase Requisition',
    )
    managerapp_date = fields.Date(
        string='Department Approval Date',
        readonly=False,
        copy=False,
    )
    manareject_date = fields.Date(
        string='Department Manager Reject Date',
        readonly=False,
    )
    userreject_date = fields.Date(
        string='Rejected Date',
        readonly=False,
        copy=False,
    )
    userrapp_date = fields.Date(
        string='Approved Date',
        readonly=False,
        copy=False,
    )
    receive_date = fields.Date(
        string='Received Date',
        readonly=False,
        copy=False,
    )
    reason = fields.Text(
        string='Reason for Requisitions',
        required=False,
        copy=True,
    )
    analytic_account_id = fields.Many2one(
        'account.analytic.account',
        string='Analytic Account',
        copy=True,
    )
    dest_location_id = fields.Many2one(
        'stock.location',
        string='Destination Location',
        required=False,
        copy=True,
    )
    delivery_picking_id = fields.Many2one(
        'stock.picking',
        string='Internal Picking',
        readonly=True,
        copy=False,
    )
    requisiton_responsible_id = fields.Many2many(
        'hr.employee',
        string='Requisition Responsible',
        copy=True,
    )
    employee_confirm_id = fields.Many2one(
        'hr.employee',
        string='Confirmed by',
        readonly=False,
        copy=False,
    )
    confirm_date = fields.Date(
        string='Confirmed Date',
        readonly=False,
        copy=False,
    )
    
    purchase_order_ids = fields.One2many(
        'purchase.order',
        'custom_requisition_id',
        string='Purchase Ordes',
    )


    approve_count_ids = fields.One2many(
        'approve.count',
        'parent_id',
        string='Approve Count',
    )
    is_received= fields.Boolean(compute='_get_status', string='Is Received')

    def _get_status(self):
        for rec in self:
            rec.is_received = self.env.user.id == rec.employee_id.user_id.id
        
    @api.model
    def create(self, vals):
        name = self.env['ir.sequence'].next_by_code('purchase.requisition.seq')
        vals.update({
            'name': name
            })
        res = super(MaterialPurchaseRequisition, self).create(vals)
        if len(res.requisiton_responsible_id) < 2:
            raise UserError(_('Atleast 2 requisiton responsible needed.'))
        return res
        
    # @api.multi
    def requisition_confirm(self):
        for rec in self:
            manager_mail_template = self.env.ref('material_purchase_requisitions.email_confirm_material_purchase_requistion')
            rec.employee_confirm_id = rec.employee_id.id
            rec.confirm_date = fields.Date.today()
            rec.state = 'dept_confirm'
            # if manager_mail_template:
            #     manager_mail_template.send_mail(self.id)
            dept_manager = rec.employee_id.department_id.manager_id
            if manager_mail_template:
                email_values = {'email_from': rec.employee_id.work_email,
                                'email_to': dept_manager.work_email}
                manager_mail_template.send_mail(self.id, email_values=email_values)
            
            if dept_manager.user_id:
                create_vals = {
					'activity_type_id': '4',
					'summary': 'Request for Material Purchase Requisition',
					'automated': True,
					'date_deadline': fields.Date.today(),
					'note': "Approve request for Purchase Requistion - "+rec.name+" .",
					'res_model_id': self.env['ir.model'].search([('model', '=', 'material.purchase.requisition')]).id,
					'res_id': rec.id,
					'user_id': dept_manager.user_id.id
				}
                self.env['mail.activity'].create(create_vals)

    
    def request_alternate_manager(self):
        for rec in self:
            manager_mail_template = self.env.ref('material_purchase_requisitions.email_confirm_material_purchase_requistion')
            alt_mgr = rec.employee_id.department_id.alternate_dept_manager

            for mg in alt_mgr:
                if not mg.work_email:
                    raise UserError(_('Email Address Of alternate department manager '+mg.name+' is not define.'))
            
                if manager_mail_template:
                    email_values = {'email_from': rec.employee_id.work_email,
                                    'email_to': mg.work_email}
                    manager_mail_template.send_mail(self.id, email_values=email_values)

                if mg.user_id:
                    create_vals = {
                        'activity_type_id': '4',
                        'summary': 'Request for Material Purchase Requisition',
                        'automated': True,
                        'date_deadline': fields.Date.today(),
                        'note': "Approve request for Purchase Requistion - "+rec.name+" .",
                        'res_model_id': self.env['ir.model'].search([('model', '=', 'material.purchase.requisition')]).id,
                        'res_id': rec.id,
                        'user_id': mg.user_id.id
                    }
                    self.env['mail.activity'].create(create_vals)
            
    # @api.multi
    def requisition_reject(self):
        for rec in self:
            rec.state = 'reject'
            rec.reject_employee_id = self.env['hr.employee'].search([('user_id', '=', self.env.uid)], limit=1)
            rec.userreject_date = fields.Date.today()

    # @api.multi
    def manager_approve(self):
        for rec in self:
            approve_emp = self.env['hr.employee'].search([('user_id', '=', self.env.uid)], limit=1)
            if approve_emp.id != rec.department_id.manager_id.id and approve_emp not in rec.department_id.alternate_dept_manager:
                raise UserError(_('Only Related Department Manager can approve.'))
                  
            if self.env.user.employee_ids.department_id.id != rec.department_id.id:
                raise UserError(_('You can not approve because of your department is different.'))
            
            rec.managerapp_date = fields.Date.today()
            rec.approve_manager_id = self.env['hr.employee'].search([('user_id', '=', self.env.uid)], limit=1)
            employee_mail_template = self.env.ref('material_purchase_requisitions.email_purchase_requisition_iruser_custom')
            for approver in rec.requisiton_responsible_id:
                email_values = {'email_from': rec.employee_id.work_email,
                                'email_to': approver.work_email}
                employee_mail_template.send_mail(self.id, email_values=email_values)
            rec.state = 'ir_approve'
            rec.activity_feedback(['mail.mail_activity_data_todo'])

    # @api.multi
    def user_approve(self):
        for rec in self:
            approve_emp = self.env['hr.employee'].search([('user_id', '=', self.env.uid)], limit=1)

            if approve_emp in self.approve_count_ids.mapped('employee_id'):
                raise UserError(_('You have already approved this requisition.'))

            if approve_emp not in self.requisiton_responsible_id:
                raise UserError(_('Only Requisition Responsible can approve.'))
            
            # rec.userrapp_date = fields.Date.today()
            rec.approve_employee_id = approve_emp
            self.approve_count_ids.create({
                'employee_id' : approve_emp.id,
                'approve_status' : True,
                'parent_id':rec.id,
                'userrapp_date':fields.Date.today()
            })

            if len(self.approve_count_ids) > 1:
                manager_mail_template = self.env.ref('material_purchase_requisitions.email_approved_material_purchase_requistion')
                if manager_mail_template:
                    email_values = {'email_from': approve_emp.work_email,
                                    'email_to': rec.employee_id.work_email}
                    manager_mail_template.send_mail(self.id, email_values=email_values)
                rec.state = 'approve'

    # @api.multi
    def reset_draft(self):
        for rec in self:
            rec.state = 'draft'

    # @api.multi
    def request_stock(self):
        if any(line.approved_qty <= 0.0 for line in self.requisition_line_ids):
            raise UserError(_("Please Enter the Approved Quantity."))

        # if any(line.approved_qty > line.qty for line in self.requisition_line_ids):
        #     raise UserError(_("Approved Quantity must same with Requested Quantiy Or Less."))
        
        stock_obj = self.env['stock.picking']
        move_obj = self.env['stock.move']
        internal_obj = self.env['stock.picking.type'].search([('code','=', 'internal')], limit=1)
        purchase_obj = self.env['purchase.order']
        purchase_line_obj = self.env['purchase.order.line']
        if not internal_obj:
            raise UserError(_('Please Specified Internal Picking Type.'))
        for rec in self:
            if not rec.requisition_line_ids:
                raise UserError(_('Please create some requisition lines.'))
            if any(line.requisition_type =='internal' for line in rec.requisition_line_ids):
                if not rec.location_id.id:
                        raise UserError(_('Select Source location under the picking details.'))
                if not rec.dest_location_id:
                    raise UserError(_('Select Destination location under the picking details.'))
                picking_vals = {
                        'partner_id' : rec.employee_id.address_home_id.id,
                        'location_id' : rec.location_id.id,
                        'location_dest_id' : rec.dest_location_id and rec.dest_location_id.id or rec.employee_id.dest_location_id.id or rec.employee_id.department_id.dest_location_id.id,
                        'picking_type_id' : internal_obj.id,
                        'note' : rec.reason,
                        'requisition_id' : rec.id,
                        'origin' : rec.name,
                    }
                stock_id = stock_obj.sudo().create(picking_vals)
                delivery_vals = {
                        'delivery_picking_id' : stock_id.id,
                    }
                rec.write(delivery_vals)
                
            po_dict = {}
            for line in rec.requisition_line_ids:
                if line.requisition_type =='internal':
                    pick_vals = {
                        'product_id' : line.product_id.id,
                        'product_uom_qty' : line.approved_qty,
                        'product_uom' : line.uom.id,
                        'location_id' : rec.location_id.id,
                        'location_dest_id' : rec.dest_location_id.id,
                        'name' : line.product_id.name,
                        'picking_id' : stock_id.id,
                    }
                    move_id = move_obj.sudo().create(pick_vals)
                else:
                    # new #
                    picking_type = self.env['stock.picking.type'].search([('code', '=', 'incoming'), ('warehouse_id.company_id', '=', rec.company_id.id), ('name', '=', 'Receipts')], limit=1)
                    if not picking_type:
                        picking_type = self.env['stock.picking.type'].search([('code', '=', 'incoming'), ('warehouse_id', '=', False)])
                    # ======= #
                    if not line.partner_id:
                        raise UserError(_('PLease Enter Atleast One Vendor on Requisition Lines'))
                    for partner in line.partner_id:
                        if partner not in po_dict:
                            po_vals = {
                                'partner_id':partner.id,
                                'currency_id':rec.env.user.company_id.currency_id.id,
                                'date_order':fields.Date.today(),
                                'company_id':rec.env.user.company_id.id,
                                'custom_requisition_id':rec.id,
                                'origin': rec.name,
                                'picking_type_id': picking_type.id,
                            }
                            purchase_order = purchase_obj.create(po_vals)
                            po_dict.update({partner:purchase_order})
                            po_line_vals =  {
                                     'product_id': line.product_id.id,
                                     'name':line.product_id.name,
                                     'product_qty': line.qty,
                                     'product_uom': line.uom.id,
                                     'date_planned': fields.Date.today(),
                                     'price_unit': line.product_id.lst_price,
                                     'order_id': purchase_order.id,
                            }
                            purchase_line_obj.sudo().create(po_line_vals)
                        else:
                            purchase_order = po_dict.get(partner)
                            po_line_vals =  {
                                 'product_id': line.product_id.id,
                                 'name':line.product_id.name,
                                 'product_qty': line.qty,
                                 'product_uom': line.uom.id,
                                 'date_planned': fields.Date.today(),
                                 'price_unit': line.product_id.lst_price,
                                 'order_id': purchase_order.id,
                            }
                            purchase_line_obj.sudo().create(po_line_vals)
                rec.state = 'stock'
    
    # @api.multi
    def action_received(self):
        for rec in self:
            rec.receive_date = fields.Date.today()
            rec.state = 'receive'
    
    # @api.multi
    def action_cancel(self):
        for rec in self:
            rec.state = 'cancel'
    
    @api.onchange('employee_id')
    def set_department(self):
        for rec in self:
            rec.department_id = rec.employee_id.department_id.id
            rec.dest_location_id = rec.employee_id.dest_location_id.id or rec.employee_id.department_id.dest_location_id.id 
            
    # @api.multi
    def show_picking(self):
        for rec in self:
            res = self.env.ref('stock.action_picking_tree_all')
            res = res.read()[0]
            res['domain'] = str([('requisition_id','=',rec.id)])
        return res
        
    # @api.multi
    def action_show_po(self):
        for rec in self:
            purchase_action = self.env.ref('purchase.purchase_rfq')
            purchase_action = purchase_action.read()[0]
            purchase_action['domain'] = str([('custom_requisition_id','=',rec.id)])
        return purchase_action
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:


class ApproveCount(models.Model):
    _name = "approve.count"

    employee_id = fields.Many2one('hr.employee', string='Approved by')
    approve_status = fields.Boolean(string='Status')
    parent_id = fields.Many2one('material.purchase.requisition', string='Purchase Requisition')
    userrapp_date = fields.Date(string='Approved Date', readonly=False)


