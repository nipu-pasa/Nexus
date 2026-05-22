from odoo import models, fields, api, _
from odoo.exceptions import UserError


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    invoice_count = fields.Integer(string='Invoices', compute='_compute_invoice_count')
    has_sale_order = fields.Boolean(string='Has Sale Order', compute='_compute_has_sale_order')

    # to check if picking is linked to a sale order
    @api.depends('origin')
    def _compute_has_sale_order(self):
        """Compute whether the picking is linked to a sale order"""
        for picking in self:
            if picking.origin:
                sale_order = self.env['sale.order'].search([('name', '=', picking.sale_id.name)], limit=1)
                picking.has_sale_order = bool(sale_order)
            else:
                picking.has_sale_order = False


    def _compute_invoice_count(self):
        """Compute the number of invoices linked to this picking"""
        for picking in self:
            # Find invoices that have lines linked to this picking's sale order and division
            invoices = self.env['account.move'].search([
                ('invoice_origin', '=', picking.origin),
                ('division_id', '=', picking.division_id.id),
                ('move_type', 'in', ['out_invoice'])
            ])
            picking.invoice_count = len(invoices)


    def action_create_invoice_from_picking(self):
        """Create invoice from picking based on division"""
        self.ensure_one()
        
        # Get the sale order
        sale_order = self.env['sale.order'].search([('name', '=', self.origin)], limit=1)
        if not sale_order:
            raise UserError(_("No sale order found for this picking."))
        
        # Get lines from this picking's division
        picking_division_lines = self._get_picking_division_lines()
        
        if not picking_division_lines:
            raise UserError(_("No invoiceable lines found for this division."))
        
        # Create invoice for this division
        invoice = self._create_invoice_for_picking_division(sale_order, picking_division_lines)
        
        # Return action to view the created invoice
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'view_mode': 'form',
            'res_id': invoice.id,
            'views': [(False, 'form')],
            'target': 'current',
        }

    def _get_picking_division_lines(self):
        """Get sale order lines that belong to this picking's division"""
        self.ensure_one()
        
        if not self.origin:
            return self.env['sale.order.line']
        
        # Find the sale order
        sale_order = self.env['sale.order'].search([('name', '=', self.origin)], limit=1)
        if not sale_order:
            return self.env['sale.order.line']
        
        # Get lines that match this picking's division and are invoiceable
        division_lines = sale_order.order_line.filtered(lambda line: 
            line.division_id.id == self.division_id.id and
            line.product_id.invoice_policy != 'order' and
            not line.display_type and
            line.qty_to_invoice > 0
        )
        
        return division_lines

    def _create_invoice_for_picking_division(self, sale_order, division_lines):
        """Create invoice for a specific division"""
        # Prepare invoice values
        invoice_vals = sale_order._prepare_invoice()
        invoice_vals.update({
            'division_id': self.division_id.id,
            'outgoing_picking_id': self.id,})
        
        # Create invoice
        invoice = self.env['account.move'].create(invoice_vals)
        
        # Create invoice lines for this division
        invoice_line_vals_list = []
        for line in division_lines:
            invoice_line_vals = line._prepare_invoice_line()
            invoice_line_vals.update({
                'division_id': self.division_id.id,
            })
            invoice_line_vals_list.append((0, 0, invoice_line_vals))
        
        # Add invoice lines
        invoice.write({'invoice_line_ids': invoice_line_vals_list})        
        return invoice

    def action_view_invoice_from_picking(self):
        """View invoices linked to this picking's division"""
        self.ensure_one()
        
        # Find invoices for this picking's division
        invoices = self.env['account.move'].search([
            ('invoice_origin', '=', self.origin),
            ('division_id', '=', self.division_id.id),
            ('move_type', 'in', ['out_invoice', 'out_refund'])
        ])
        
        if not invoices:
            # If no invoices, create one
            return self.action_create_invoice_from_picking()
        elif len(invoices) == 1:
            # Show form view for single invoice
            return {
                'type': 'ir.actions.act_window',
                'res_model': 'account.move',
                'view_mode': 'form',
                'res_id': invoices.id,
                'views': [(False, 'form')],
            }
        else:
            # Show list view for multiple invoices
            return {
                'type': 'ir.actions.act_window',
                'name': f'Invoices - {self.name}',
                'res_model': 'account.move',
                'view_mode': 'list,form',
                'domain': [('id', 'in', invoices.ids)],
                'context': {'create': False},
            }
        
    credit_note_count = fields.Integer(string='Credit Notes', compute='_compute_credit_note_count')

    def _compute_credit_note_count(self):
        """Compute the number of credit notes linked to this picking"""
        for picking in self:
            # Find credit notes (refunds) for this picking's division
            credit_notes = self.env['account.move'].search([
                ('outgoing_picking_id', '=', picking.name),
                ('division_id', '=', picking.division_id.id),
                ('move_type', '=', 'out_refund')
            ])
            picking.credit_note_count = len(credit_notes)

    def action_create_credit_note_from_picking(self):
        """Create credit note from returned picking based on division"""
        self.ensure_one()
        
        # Validate that this is a return picking
        if not self._is_return_picking():
            raise UserError(_("Credit notes can only be created from return pickings."))
        
        # Get the original sale order
        sale_order = self.env['sale.order'].search([('name', '=', self.sale_id.name)], limit=1)
        if not sale_order:
            raise UserError(_("No sale order found for this picking."))
        
        # Find the original invoice that matches the outgoing picking and return relationship
        original_invoice = self._find_original_invoice_for_return()
        
        # Since picking is division-wise, we can use the same invoice creation method
        # but change the move_type to 'out_refund' for credit note
        credit_note = self._create_invoice_for_picking_division(sale_order, sale_order.order_line)
        
        # Convert to credit note by changing move_type and making amounts negative
        credit_note_vals = {
            'move_type': 'out_refund',
        }
        
        # Set the ref_invoice_number if original invoice was found
        if original_invoice:
            credit_note_vals['ref_invoice_number'] = original_invoice.name
            credit_note_vals['reversed_entry_id'] = original_invoice.id
            credit_note_vals['ref'] = original_invoice.name
        
        credit_note.write(credit_note_vals)
        
        # Make all line amounts negative for credit note
        for line in credit_note.invoice_line_ids:
            line.write({
                'price_unit': -abs(line.price_unit),
                'quantity': line.quantity,  # Keep the same quantity but negative amount
            })
        
        # Return action to view the created credit note
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'view_mode': 'form',
            'res_id': credit_note.id,
            'views': [(False, 'form')],
            'target': 'current',
        }

    def _find_original_invoice_for_return(self):
        """Find the original invoice that matches the outgoing picking and return relationship"""
        self.ensure_one()
        
        # Get the original outgoing picking from the return
        original_picking = self.return_id
        
        if not original_picking:
            # Try to find original picking through return link
            original_picking = self.env['stock.picking'].search([
                ('return_id', '=', self.id)
            ], limit=1)
        
        if original_picking:
            # Find invoices that reference the original outgoing picking
            original_invoices = self.env['account.move'].search([
                ('outgoing_picking_id', '=', original_picking.id),
                ('move_type', 'in', ['out_invoice', 'out_refund'])  # Look for original invoices or existing credit notes
            ])
            
            # Prefer original invoice over credit notes
            original_invoice = original_invoices.filtered(lambda inv: inv.move_type == 'out_invoice')
            if original_invoice:
                return original_invoice[0]
            elif original_invoices:
                return original_invoices[0]
        
        return False

    def _is_return_picking(self):
        """Check if this picking is a return"""
        self.ensure_one()
        # Returns typically have location_dest as internal and location_id as customer
        return (self.picking_type_code == 'incoming' and 
                self.location_dest_id.usage == 'internal' and
                self.location_id.usage == 'customer')

    def action_view_credit_note_from_picking(self):
        """View credit notes linked to this picking's division"""
        self.ensure_one()
        
        # Find credit notes for this picking's division
        credit_notes = self.env['account.move'].search([
                ('outgoing_picking_id', '=', self.name),
                ('division_id', '=', self.division_id.id),
                ('move_type', '=', 'out_refund')
            ])
        
        if not credit_notes:
            # If no credit notes, create one
            return self.action_create_credit_note_from_picking()
        elif len(credit_notes) == 1:
            # Show form view for single credit note
            return {
                'type': 'ir.actions.act_window',
                'res_model': 'account.move',
                'view_mode': 'form',
                'res_id': credit_notes.id,
                'views': [(False, 'form')],
            }
        else:
            # Show list view for multiple credit notes
            return {
                'type': 'ir.actions.act_window',
                'name': f'Credit Notes - {self.name}',
                'res_model': 'account.move',
                'view_mode': 'list,form',
                'domain': [('id', 'in', credit_notes.ids)],
                'context': {'create': False},
            }