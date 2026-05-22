from odoo import  models, _, fields
import logging

_logger = logging.getLogger(__name__)

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def _create_picking_for_division(self):
        """Create separate stock pickings for each division in the sale order"""
        StockPicking = self.env['stock.picking']
        
        for order in self.filtered(lambda so: so.state in ('sale', 'done')):
            if any(product.type in ['consu', 'product'] for product in order.order_line.product_id):
                order = order.with_company(order.company_id)
                
                # Group lines by division
                lines_by_division = {}
                for line in order.order_line:
                    if line.product_id.type in ['consu', 'product']:
                        division_id = line.division_id.id if line.division_id else False
                        if division_id not in lines_by_division:
                            lines_by_division[division_id] = []
                        lines_by_division[division_id].append(line)
                
                # Create picking for each division
                for division_id, lines in lines_by_division.items():
                    # Prepare picking data with division_id
                    res = order._prepare_picking_vals(division_id)
                    
                    # Create picking
                    picking = StockPicking.with_user(self.env.user._is_internal() and self.env.user.id).create(res)
                    
                    # Create stock moves for this division's lines
                    moves = order.order_line._create_division_wise_stock_moves(picking, lines)
                    moves = moves.filtered(lambda x: x.state not in ('done', 'cancel'))._action_confirm()
                    
                    # Set sequence for moves
                    seq = 0
                    for move in sorted(moves, key=lambda move: move.date):
                        seq += 5
                        move.sequence = seq
                    
                    moves._action_assign()
                    
                    picking.message_post_with_source(
                        'mail.message_origin_link',
                        render_values={'self': picking, 'origin': order},
                        subtype_xmlid='mail.mt_note',
                    )
        return True

    

    def _prepare_picking_vals(self, division_id=False):
        """Prepare values for creating a stock picking"""
        warehouse = self.warehouse_id
        
        # Ensure procurement group exists
        if not self.procurement_group_id:
            self.procurement_group_id = self.env['procurement.group'].create({
                'name': self.name,
                'move_type': self.picking_policy,
                'sale_id': self.id,
                'partner_id': self.partner_id.id,
            })
        
        picking_vals = {
            'picking_type_id': warehouse.out_type_id.id,
            'partner_id': self.partner_shipping_id.id,
            'user_id': False,
            'date': self.date_order,
            'origin': self.name,
            'location_dest_id': self._get_destination_location(),
            'location_id': warehouse.out_type_id.default_location_src_id.id,
            'company_id': self.company_id.id,
            'division_id': division_id,
            'sale_id': self.id,
            'group_id': self.procurement_group_id.id,
        }
        
        return picking_vals

    def _get_destination_location(self):
        """Get the destination location for the picking"""
        partner = self.partner_shipping_id
        if partner and partner.property_stock_customer:
            return partner.property_stock_customer.id
        else:
            warehouse = self.warehouse_id
            return warehouse.out_type_id.default_location_dest_id.id

    def action_confirm(self):
        """Override action_confirm to create division-wise pickings"""
        # First, confirm the sale order using the standard process
        result = super(SaleOrder, self).action_confirm()
        
        self._create_picking_for_division()
        
        # Force refresh of computed fields
        for order in self:
            order.env.invalidate_all()  # Clear all cache
            order._compute_picking_ids() 
            
        return result


    # Custom field for delivery count (for delivery count smart button)
    picking_count = fields.Integer(
        string='Delivery Orders', 
        compute='_compute_picking_count'
    )

    def _compute_picking_count(self):
        """Custom computation for picking count - uses origin for reliability"""
        for order in self:
            # Find pickings by origin (more reliable than sale_id)
            pickings = self.env['stock.picking'].search([
                ('origin', '=', order.name),
                ('picking_type_id.code', '=', 'outgoing'),
                ('state', 'not in', ['rejected'])
            ])
            order.picking_count = len(pickings)

    # def action_view_delivery_custom(self):
    #     """Custom action to view delivery pickings - uses origin for reliability"""
    #     self.ensure_one()
        
    #     # Find pickings by origin (most reliable method)
    #     pickings = self.env['stock.picking'].search([
    #         ('origin', '=', self.name),
    #         ('picking_type_id.code', '=', 'outgoing')
    #     ])
        
    #     if not pickings:
    #         # Show form to create new picking
    #         action = self.env['ir.actions.actions']._for_xml_id('stock.action_picking_tree_all')
    #         action['views'] = [(self.env.ref('stock.view_picking_form').id, 'form')]
    #         action['context'] = {
    #             'default_origin': self.name,
    #             'default_picking_type_id': self.warehouse_id.out_type_id.id,
    #             'default_partner_id': self.partner_shipping_id.id,
    #             'default_sale_id': self.id,
    #         }
    #         return action
    #     elif len(pickings) == 1:
    #         # Show form view for single picking
    #         return {
    #             'type': 'ir.actions.act_window',
    #             'res_model': 'stock.picking',
    #             'view_mode': 'form',
    #             'res_id': pickings.id,
    #             'views': [(False, 'form')],
    #             'context': {'create': False},
    #         }
    #     else:
    #         # Show tree view for multiple pickings
    #         return {
    #             'type': 'ir.actions.act_window',
    #             'name': f'Delivery Orders - {self.name}',
    #             'res_model': 'stock.picking',
    #             'view_mode': 'list,form',
    #             'domain': [('id', 'in', pickings.ids)],
    #             'context': {'create': False},
    #         }