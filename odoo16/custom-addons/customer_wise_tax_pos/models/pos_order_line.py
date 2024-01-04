from odoo import api, models

class PosOrderLine(models.Model):
    _inherit = "pos.order.line"

    @api.depends('order_id', 'order_id.fiscal_position_id')
    def _get_tax_ids_after_fiscal_position(self):
        for line in self:
            if line.order_id.partner_id and line.order_id.partner_id.tax_id and line.order_id.partner_id.amount_type == 'percent' and line.order_id.config_id.is_customer_tax:
                line.tax_ids_after_fiscal_position = line.order_id.partner_id.tax_id
            else:
                if line.order_id.partner_id and line.order_id.partner_id.tax_id and line.order_id.partner_id.amount_type == 'fixed' and not line.order_id.is_fixed_tax_amount and line.order_id.config_id.is_customer_tax:
                    line.tax_ids_after_fiscal_position = line.order_id.partner_id.tax_id
                    line.order_id.is_fixed_tax_amount = True

                else:
                    line.tax_ids_after_fiscal_position = line.order_id.fiscal_position_id.map_tax(line.tax_ids)
                