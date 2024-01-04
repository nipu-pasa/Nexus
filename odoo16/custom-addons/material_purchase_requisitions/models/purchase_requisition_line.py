# -*- coding: utf-8 -*-

from odoo import models, fields, api
import odoo.addons.decimal_precision as dp


class MaterialPurchaseRequisitionLine(models.Model):
    _name = "material.purchase.requisition.line"

    requisition_id = fields.Many2one(
        'material.purchase.requisition',
        string='Requisitions',
    )
    product_id = fields.Many2one(
        'product.product',
        string='Product',
        required=True,
    )
    qty_available = fields.Float(
        string='Quantity On Hand',
        related='product_id.qty_available',
    )
    standard_price = fields.Float(
        string='Cost', 
        required=True,
    )
    total_cost = fields.Float(
        string='Total Cost',
        compute='_compute_total_cost',
        store=True,
    )
#     layout_category_id = fields.Many2one(
#         'sale.layout_category',
#         string='Section',
#     )
    description = fields.Char(
        string='Description',
        required=True,
    )
    qty = fields.Float(
        string='Quantity',
        default=1,
        required=True,
    )
    uom = fields.Many2one(
        'uom.uom',
        string='Unit of Measure',
        required=True,
    )
    partner_id = fields.Many2many(
        'res.partner',
        string='Vendors',
    )
    requisition_type = fields.Selection(
        selection=[
            ('internal', 'Internal Picking'),
            ('purchase', 'Purchase Order'),
        ],
        string='Requisition Action',
        default='internal',
        required=True,
    )
    emp_id = fields.Many2one('hr.employee', string='Partner',
                             related='requisition_id.employee_id', store=True, readonly=True, related_sudo=False)

    approved_qty = fields.Float('Approved Qty', track_visibility='onchange',
                                digits=dp.get_precision('Product Unit of Measure'))

    @api.onchange('product_id')
    def onchange_product_id(self):
        for rec in self:
            rec.description = rec.product_id.name
            rec.uom = rec.product_id.uom_id.id
            rec.standard_price = rec.product_id.standard_price
            
    @api.depends('product_id', 'standard_price', 'qty')
    def _compute_total_cost(self):
        for rec in self:
            rec.total_cost = max(0.0, rec.qty * rec.standard_price)

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
