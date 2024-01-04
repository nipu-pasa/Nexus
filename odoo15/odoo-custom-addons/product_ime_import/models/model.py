# -*- coding: utf-8 -*-
from odoo import api, fields, models, _
from collections import defaultdict

class ProductionLot(models.Model):
    _inherit = ['stock.production.lot']

    chasis = fields.Char('Chasis No.')
    registration = fields.Char('Registration No.')
    color = fields.Char('Color')

class ProductionLotLine(models.Model):
    _inherit = ['stock.move.line']

    chasis = fields.Char('Chasis No.')
    registration = fields.Char('Registration No.')
    color = fields.Char('Color')


    # def _action_done(self):
    #     """ This method is called during a move's `action_done`. It'll actually move a quant from
    #     the source location to the destination location, and unreserve if needed in the source
    #     location.

    #     This method is intended to be called on all the move lines of a move. This method is not
    #     intended to be called when editing a `done` move (that's what the override of `write` here
    #     is done.
    #     """
    #     Quant = self.env['stock.quant']

    #     # First, we loop over all the move lines to do a preliminary check: `qty_done` should not
    #     # be negative and, according to the presence of a picking type or a linked inventory
    #     # adjustment, enforce some rules on the `lot_id` field. If `qty_done` is null, we unlink
    #     # the line. It is mandatory in order to free the reservation and correctly apply
    #     # `action_done` on the next move lines.
    #     ml_ids_tracked_without_lot = OrderedSet()
    #     ml_ids_to_delete = OrderedSet()
    #     ml_ids_to_create_lot = OrderedSet()
    #     for ml in self:
    #         # Check here if `ml.qty_done` respects the rounding of `ml.product_uom_id`.
    #         uom_qty = float_round(ml.qty_done, precision_rounding=ml.product_uom_id.rounding, rounding_method='HALF-UP')
    #         precision_digits = self.env['decimal.precision'].precision_get('Product Unit of Measure')
    #         qty_done = float_round(ml.qty_done, precision_digits=precision_digits, rounding_method='HALF-UP')
    #         if float_compare(uom_qty, qty_done, precision_digits=precision_digits) != 0:
    #             raise UserError(_('The quantity done for the product "%s" doesn\'t respect the rounding precision '
    #                               'defined on the unit of measure "%s". Please change the quantity done or the '
    #                               'rounding precision of your unit of measure.') % (ml.product_id.display_name, ml.product_uom_id.name))

    #         qty_done_float_compared = float_compare(ml.qty_done, 0, precision_rounding=ml.product_uom_id.rounding)
    #         if qty_done_float_compared > 0:
    #             if ml.product_id.tracking != 'none':
    #                 picking_type_id = ml.move_id.picking_type_id
    #                 if picking_type_id:
    #                     if picking_type_id.use_create_lots:
    #                         # If a picking type is linked, we may have to create a production lot on
    #                         # the fly before assigning it to the move line if the user checked both
    #                         # `use_create_lots` and `use_existing_lots`.
    #                         if ml.lot_name and not ml.lot_id:
    #                             lot = self.env['stock.production.lot'].search([
    #                                 ('company_id', '=', ml.company_id.id),
    #                                 ('product_id', '=', ml.product_id.id),
    #                                 ('name', '=', ml.lot_name),
    #                                 ('chasis', '=', ml.chasis),
    #                                 ('registration', '=', ml.registration),
    #                                 ('color', '=', ml.color),
    #                             ], limit=1)
    #                             if lot:
    #                                 ml.lot_id = lot.id
    #                             else:
    #                                 ml_ids_to_create_lot.add(ml.id)
    #                     elif not picking_type_id.use_create_lots and not picking_type_id.use_existing_lots:
    #                         # If the user disabled both `use_create_lots` and `use_existing_lots`
    #                         # checkboxes on the picking type, he's allowed to enter tracked
    #                         # products without a `lot_id`.
    #                         continue
    #                 elif ml.is_inventory:
    #                     # If an inventory adjustment is linked, the user is allowed to enter
    #                     # tracked products without a `lot_id`.
    #                     continue

    #                 if not ml.lot_id and ml.id not in ml_ids_to_create_lot:
    #                     ml_ids_tracked_without_lot.add(ml.id)
    #         elif qty_done_float_compared < 0:
    #             raise UserError(_('No negative quantities allowed'))
    #         elif not ml.is_inventory:
    #             ml_ids_to_delete.add(ml.id)

    #     if ml_ids_tracked_without_lot:
    #         mls_tracked_without_lot = self.env['stock.move.line'].browse(ml_ids_tracked_without_lot)
    #         raise UserError(_('You need to supply a Lot/Serial Number for product: \n - ') +
    #                           '\n - '.join(mls_tracked_without_lot.mapped('product_id.display_name')))
    #     ml_to_create_lot = self.env['stock.move.line'].browse(ml_ids_to_create_lot)
    #     ml_to_create_lot._create_and_assign_production_lot()

    #     mls_to_delete = self.env['stock.move.line'].browse(ml_ids_to_delete)
    #     mls_to_delete.unlink()

    #     mls_todo = (self - mls_to_delete)
    #     mls_todo._check_company()

    #     # Now, we can actually move the quant.
    #     ml_ids_to_ignore = OrderedSet()
    #     for ml in mls_todo:
    #         if ml.product_id.type == 'product':
    #             rounding = ml.product_uom_id.rounding

    #             # if this move line is force assigned, unreserve elsewhere if needed
    #             if not ml.move_id._should_bypass_reservation(ml.location_id) and float_compare(ml.qty_done, ml.product_uom_qty, precision_rounding=rounding) > 0:
    #                 qty_done_product_uom = ml.product_uom_id._compute_quantity(ml.qty_done, ml.product_id.uom_id, rounding_method='HALF-UP')
    #                 extra_qty = qty_done_product_uom - ml.product_qty
    #                 ml._free_reservation(ml.product_id, ml.location_id, extra_qty, lot_id=ml.lot_id, package_id=ml.package_id, owner_id=ml.owner_id, ml_ids_to_ignore=ml_ids_to_ignore)
    #             # unreserve what's been reserved
    #             if not ml.move_id._should_bypass_reservation(ml.location_id) and ml.product_id.type == 'product' and ml.product_qty:
    #                 try:
    #                     Quant._update_reserved_quantity(ml.product_id, ml.location_id, -ml.product_qty, lot_id=ml.lot_id, package_id=ml.package_id, owner_id=ml.owner_id, strict=True)
    #                 except UserError:
    #                     Quant._update_reserved_quantity(ml.product_id, ml.location_id, -ml.product_qty, lot_id=False, package_id=ml.package_id, owner_id=ml.owner_id, strict=True)

    #             # move what's been actually done
    #             quantity = ml.product_uom_id._compute_quantity(ml.qty_done, ml.move_id.product_id.uom_id, rounding_method='HALF-UP')
    #             available_qty, in_date = Quant._update_available_quantity(ml.product_id, ml.location_id, -quantity, lot_id=ml.lot_id, package_id=ml.package_id, owner_id=ml.owner_id)
    #             if available_qty < 0 and ml.lot_id:
    #                 # see if we can compensate the negative quants with some untracked quants
    #                 untracked_qty = Quant._get_available_quantity(ml.product_id, ml.location_id, lot_id=False, package_id=ml.package_id, owner_id=ml.owner_id, strict=True)
    #                 if untracked_qty:
    #                     taken_from_untracked_qty = min(untracked_qty, abs(quantity))
    #                     Quant._update_available_quantity(ml.product_id, ml.location_id, -taken_from_untracked_qty, lot_id=False, package_id=ml.package_id, owner_id=ml.owner_id)
    #                     Quant._update_available_quantity(ml.product_id, ml.location_id, taken_from_untracked_qty, lot_id=ml.lot_id, package_id=ml.package_id, owner_id=ml.owner_id)
    #             Quant._update_available_quantity(ml.product_id, ml.location_dest_id, quantity, lot_id=ml.lot_id, package_id=ml.result_package_id, owner_id=ml.owner_id, in_date=in_date)
    #         ml_ids_to_ignore.add(ml.id)
    #     # Reset the reserved quantity as we just moved it to the destination location.
    #     mls_todo.with_context(bypass_reservation_update=True).write({
    #         'product_uom_qty': 0.00,
    #         'date': fields.Datetime.now(),
    #     })
        
        
    # def _get_value_production_lot(self):
    #     self.ensure_one()
    #     return {
    #         'company_id': self.company_id.id,
    #         'name': self.lot_name,
    #         'chasis': self.chasis,
    #         'registration': self.registration,
    #         'color': self.color,
    #         'product_id': self.product_id.id
    #     }
    
    def _create_and_assign_production_lot(self):
        """ Creates and assign new production lots for move lines."""
        lot_vals = []
        # It is possible to have multiple time the same lot to create & assign,
        # so we handle the case with 2 dictionaries.
        key_to_index = {}  # key to index of the lot
        key_to_mls = defaultdict(lambda: self.env['stock.move.line'])  # key to all mls
        for ml in self:
            key = (ml.company_id.id, ml.product_id.id, ml.lot_name)
            key_to_mls[key] |= ml
            if ml.tracking != 'lot' or key not in key_to_index:
                key_to_index[key] = len(lot_vals)
                lot_vals.append({
                    'company_id': ml.company_id.id,
                    'name': ml.lot_name,
                    'chasis': ml.chasis,
                    'registration': ml.registration,
                    'color': ml.color,
                    'product_id': ml.product_id.id
                })

        lots = self.env['stock.production.lot'].create(lot_vals)
        for key, mls in key_to_mls.items():
            mls._assign_production_lot(lots[key_to_index[key]].with_prefetch(lots._ids))  # With prefetch to reconstruct the ones broke by accessing by index


class StockMoveExt(models.Model):
    _inherit = ['stock.move']
    
    has_chasis = fields.Boolean('Has Chasis?', default=False)
    has_registration = fields.Boolean('Has Registration?', default=False)
    has_color = fields.Boolean('Has Color?', default=False)


    @api.onchange('move_line_ids', 'move_line_nosuggest_ids', 'picking_type_id')
    def _onchange_move_line_ids(self):
        if not self.picking_type_id.use_create_lots:
            # This onchange manages the creation of multiple lot name. We don't
            # need that if the picking type disallows the creation of new lots.
            return

        breaking_char = '\n'
        if self.picking_type_id.show_reserved:
            move_lines = self.move_line_ids
        else:
            move_lines = self.move_line_nosuggest_ids

        for move_line in move_lines:
            # Look if the `lot_name` contains multiple values.
            if move_line.lot_name and move_line.chasis and move_line.registration and move_line.color:                
                if breaking_char in (move_line.lot_name or ''):
                                       
                    # For Lot Name #
                    split_lines = move_line.lot_name.split(breaking_char)
                    split_lines = list(filter(None, split_lines))
                    move_line.lot_name = split_lines[0]
                    
                    # For Chasis #
                    split_chasis_lines = move_line.chasis.split(breaking_char)
                    split_chasis_lines = list(filter(None, split_chasis_lines))
                    move_line.chasis = split_chasis_lines[0]

                    # For Color #
                    split_color_lines = move_line.color.split(breaking_char)
                    split_color_lines = list(filter(None, split_color_lines))
                    move_line.color = split_color_lines[0]

                    # For Registration #
                    split_registration_lines = move_line.registration.split(breaking_char)
                    split_registration_lines = list(filter(None, split_registration_lines))
                    move_line.registration = split_registration_lines[0]
                    
                    splitted_lines = list(zip(split_lines[1:], split_chasis_lines[1:], split_color_lines[1:], split_registration_lines[1:]))
                    move_lines_commands = self._generate_serial_move_line_commands(
                        splitted_lines,
                        origin_move_line=move_line,
                    )
                    if self.picking_type_id.show_reserved:
                        self.update({'move_line_ids': move_lines_commands})
                    else:
                        self.update({'move_line_nosuggest_ids': move_lines_commands})
                    existing_lots = self.env['stock.production.lot'].search([
                        ('company_id', '=', self.company_id.id),
                        ('product_id', '=', self.product_id.id),
                        ('name', 'in', split_lines),
                    ])
                    if existing_lots:
                        return {
                            'warning': {'title': _('Warning'), 'message': _('Existing Serial Numbers (%s). Please correct the serial numbers encoded.') % ','.join(existing_lots.mapped('display_name'))}
                        }
                    break
        
        

    def _generate_serial_move_line_commands(self, lot_names, origin_move_line=None):
        """Return a list of commands to update the move lines (write on
        existing ones or create new ones).
        Called when user want to create and assign multiple serial numbers in
        one time (using the button/wizard or copy-paste a list in the field).

        :param lot_names: A list containing all serial number to assign.
        :type lot_names: list
        :param origin_move_line: A move line to duplicate the value from, default to None
        :type origin_move_line: record of :class:`stock.move.line`
        :return: A list of commands to create/update :class:`stock.move.line`
        :rtype: list
        """
        self.ensure_one()

        # Select the right move lines depending of the picking type configuration.
        move_lines = self.env['stock.move.line']
        if self.picking_type_id.show_reserved:
            move_lines = self.move_line_ids.filtered(lambda ml: not ml.lot_id and not ml.lot_name)
        else:
            move_lines = self.move_line_nosuggest_ids.filtered(lambda ml: not ml.lot_id and not ml.lot_name)

        if origin_move_line:
            location_dest = origin_move_line.location_dest_id
        else:
            location_dest = self.location_dest_id._get_putaway_strategy(self.product_id, quantity=1, packaging=self.product_packaging_id)
        move_line_vals = {
            'picking_id': self.picking_id.id,
            'location_dest_id': location_dest.id,
            'location_id': self.location_id.id,
            'product_id': self.product_id.id,
            'product_uom_id': self.product_id.uom_id.id,
            'qty_done': 1,
        }
        if origin_move_line:
            # `owner_id` and `package_id` are taken only in the case we create
            # new move lines from an existing move line. Also, updates the
            # `qty_done` because it could be usefull for products tracked by lot.
            move_line_vals.update({
                'owner_id': origin_move_line.owner_id.id,
                'package_id': origin_move_line.package_id.id,
                'qty_done': origin_move_line.qty_done or 1,
            })

        move_lines_commands = []
        for lot_name, chasis, color,registration in lot_names:
            # We write the lot name on an existing move line (if we have still one)...
            if move_lines:
                move_lines_commands.append((1, move_lines[0].id, {
                    'lot_name': lot_name,
                    'chasis': chasis,
                    'color': color,
                    'registration': registration,
                    'qty_done': 1,
                }))
                move_lines = move_lines[1:]
            # ... or create a new move line with the serial name.
            else:
                move_line_cmd = dict(move_line_vals, lot_name=lot_name, chasis=chasis, color=color, registration=registration)
                move_lines_commands.append((0, 0, move_line_cmd))
        return move_lines_commands
                
                
  