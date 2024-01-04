from odoo import fields, models, _, api
from dateutil.relativedelta import relativedelta
from datetime import datetime, date, timedelta
from odoo.fields import Command
from odoo.exceptions import ValidationError
from odoo.tools import format_date
from dateutil.relativedelta import relativedelta
import calendar
INTERVAL_FACTOR = {
    'day': 30.437,  # average number of days per month over the year,
    'week': 30.437 / 7.0,
    'month': 1.0,
    'year': 1.0 / 12.0,
}


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    @api.depends('product_id', 'product_uom', 'product_uom_qty')
    def _compute_price_unit(self):
        for line in self:
            # check if there is already invoiced amount. if so, the price shouldn't change as it might have been
            # manually edited
            if line.qty_invoiced > 0:
                continue
            if not line.product_uom or not line.product_id or not line.order_id.pricelist_id:
                line.price_unit = 0.0
            else:
                if line.order_id.is_subscription:
                    line.price_unit = self.get_unit_price(line)
                else:
                    price = line.with_company(line.company_id)._get_display_price()
                    line.price_unit = line.product_id._get_tax_included_unit_price(
                        line.company_id,
                        line.order_id.currency_id,
                        line.order_id.date_order,
                        'sale',
                        fiscal_position=line.order_id.fiscal_position_id,
                        product_price_unit=price,
                        product_currency=line.currency_id
                    )

    def get_unit_price(self,line):
        price = 0.0
        template_lines = line.order_id.sale_order_template_id.sale_order_template_line_ids
        line_price = template_lines.filtered(lambda p: p.product_id.id == line.product_id.id)
        price = line_price.price_unit
        if line.product_id.recurring_invoice:
            current_date = line.order_id.start_date if line.order_id.start_date else line.order_id.date_order.date()
            current_day = current_date.day
            res = calendar.monthrange(current_date.year, current_date.month)
            last_day = res[1]
            price = round(round((price/30),2)*(last_day-current_day+1),2) if current_day != 1 and price > 0.0 else price
        return price
    
    @api.depends('temporal_type', 'price_subtotal', 'pricing_id')
    def _compute_recurring_monthly(self):
        subscription_lines = self.filtered(lambda l: l.temporal_type == 'subscription')
        for line in subscription_lines:
            if not line.order_id.recurrence_id:
                continue
            if line.order_id.recurrence_id.unit not in INTERVAL_FACTOR.keys():
                raise ValidationError(_("The time unit cannot be used. Please chose one of these unit: %s.",
                                        ", ".join(['Month, Year', 'One Time'])))
            line.recurring_monthly = line.product_id.list_price * INTERVAL_FACTOR[line.order_id.recurrence_id.unit] / line.order_id.recurrence_id.duration
        (self - subscription_lines).recurring_monthly = 0

    def _get_renew_upsell_values(self, subscription_management, period_end=None):
        order_lines = []
        description_needed = False
        for line in self:
            if line.temporal_type != 'subscription':
                continue
            partner_lang = line.order_id.partner_id.lang
            line = line.with_context(lang=partner_lang) if partner_lang else line
            product = line.product_id
            order_lines.append((0, 0, {
                'parent_line_id': line.id,
                'temporal_type': 'subscription',
                'product_id': product.id,
                'product_uom': line.product_uom.id,
                'product_uom_qty': 0 if subscription_management == 'upsell' else line.product_uom_qty,
                'price_unit': line.product_id.list_price,
            }))
            description_needed = True
        if subscription_management == 'upsell' and description_needed and period_end:
            format_start = format_date(self.env, fields.Date.today())
            end_period = period_end - relativedelta(days=1)  # the period ends the day before the next invoice
            format_next_invoice = format_date(self.env, end_period)
            order_lines.append((
                0,
                0,
                {
                    'display_type': 'line_note',
                    'sequence': 999,
                    'name': _('Recurring product are discounted according to the prorated period from %s to %s', format_start, format_next_invoice)
                }
            ))

        return order_lines


    def _prepare_invoice_line(self, **optional_values):
        self.ensure_one()
        res = super()._prepare_invoice_line(**optional_values)
        if self.order_id.is_subscription:
            next_inv_date = self.order_id.next_invoice_date
            next_month = next_inv_date.replace(day=28) + timedelta(days=4)
            last_date = next_month - timedelta(days=next_month.day)
            if self.invoice_lines.move_id:
                template_lines = self.order_id.sale_order_template_id.sale_order_template_line_ids
                line_price = template_lines.filtered(lambda p: p.product_id.id == self.product_id.id)[0]
                price = line_price.price_unit
                if next_inv_date < last_date:
                    res.update({
                        'price_unit': self._get_closed_price(next_inv_date, price),
                        'name':self.product_id.name
                    })
                else:
                    res.update({
                        'price_unit': price,
                        'name':self.product_id.name
                    })
            else:
                 res.update({
                        'name':self.product_id.name
                    })

        return res
    
    def _get_closed_price(self, next_inv_date, price):
        return round(round((price/30),2)*next_inv_date.day,2)

    @api.depends('temporal_type', 'price_subtotal', 'pricing_id')
    def _compute_recurring_monthly(self):
        subscription_lines = self.filtered(lambda l: l.temporal_type == 'subscription')
        for line in subscription_lines:
            if not line.order_id.recurrence_id:
                continue
            if line.order_id.recurrence_id.unit not in INTERVAL_FACTOR.keys():
                raise ValidationError(_("The time unit cannot be used. Please chose one of these unit: %s.",
                                        ", ".join(['Month, Year', 'One Time'])))
            line.recurring_monthly = line.price_subtotal 
        (self - subscription_lines).recurring_monthly = 0