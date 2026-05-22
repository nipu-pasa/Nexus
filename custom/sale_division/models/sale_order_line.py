from odoo import  fields, models, _
from odoo.tools.float_utils import float_compare
import logging

_logger = logging.getLogger(__name__)

class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    division_id = fields.Many2one('res.division', string='Division', 
        related='product_id.division_id', store=True)

    def _create_division_wise_stock_moves(self, picking, lines=None):
        """Create stock moves for specific sale order lines in the given picking."""
        values = []
        
        # Convert lines to recordset if it's a list
        if lines and isinstance(lines, list):
            line_ids = [line.id for line in lines if hasattr(line, 'id')]
            target_lines = self.env['sale.order.line'].browse(line_ids)
        else:
            # Use the provided lines or self if no lines provided
            target_lines = lines or self
        
        target_lines = target_lines.filtered(lambda l: not l.display_type and l.product_id.type in ['consu', 'product'])
        
        for line in target_lines:
            # Only process lines that match the picking division
            picking_division_id = picking.division_id.id if picking.division_id else False
            line_division_id = line.division_id.id if line.division_id else False
            
            if picking_division_id == line_division_id:
                for val in line._prepare_divisionwise_stock_moves(picking):
                    values.append(val)

        _logger.info("The values for stock move are ==================%s", values)
        if values:
            return self.env['stock.move'].create(values)
        return self.env['stock.move']

    def _prepare_divisionwise_stock_moves(self, picking):
        """Prepare the stock moves data for one order line."""
        self.ensure_one()
        res = []
        if self.product_id.type not in ['consu', 'product']:
            return res

        # Get the quantity to move
        qty_to_move = self.product_uom_qty - self.qty_delivered
        
        if float_compare(qty_to_move, 0.0, precision_rounding=self.product_uom.rounding) > 0:
            product_uom_qty, product_uom = self.product_uom._adjust_uom_quantities(
                qty_to_move, self.product_id.uom_id
            )
            res.append(self._prepare_divisionwise_stock_move_vals(picking, product_uom_qty, product_uom))
        
        return res

    def _action_launch_stock_rule(self, previous_product_uom_qty=False):
        return True

    def _prepare_divisionwise_stock_move_vals(self, picking, product_uom_qty, product_uom):
        """Prepare stock move values for sale order line."""
        self.ensure_one()
        
        return {
            'name': (self.product_id.display_name or '')[:2000],
            'product_id': self.product_id.id,
            'product_uom_qty': product_uom_qty,
            'product_uom': product_uom.id,
            'location_id': picking.location_id.id,
            'location_dest_id': picking.location_dest_id.id,
            'picking_id': picking.id,
            'partner_id': picking.partner_id.id,
            'company_id': self.order_id.company_id.id,
            'price_unit': self.price_unit,
            'sale_line_id': self.id, 
            'state': 'draft',
            'picking_type_id': picking.picking_type_id.id,
            'group_id': self.order_id.procurement_group_id.id,
            'origin': self.order_id.name,
            'description_picking': self.name,
            'warehouse_id': self.order_id.warehouse_id.id,
            'product_packaging_id': self.product_packaging_id.id,
            'sequence': self.sequence,
        }