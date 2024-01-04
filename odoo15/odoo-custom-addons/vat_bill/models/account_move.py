import json
import requests
from collections import defaultdict
from datetime import datetime
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError
from odoo.tools import float_is_zero
import nepali_datetime
from num2words import num2words

# import logging
# _logger = logging.getLogger(__name__)


class AccountMoveInherited(models.Model):
    _inherit = 'account.move'

    @api.model
    def run_sql_my(self, qry):
        self._cr.execute(qry)

    def _get_invoiced_lot_values(self):
        """ Get and prepare data to show a table of invoiced lot on the invoice's report. """
        self.ensure_one()

        res = super(AccountMoveInherited, self)._get_invoiced_lot_values()

        if self.state == 'draft':
            return res

        sale_lines = self.invoice_line_ids.sale_line_ids
        sale_orders = sale_lines.order_id
        stock_move_lines = sale_lines.move_ids.filtered(
            lambda r: r.state == 'done').move_line_ids

        # Get the other customer invoices and refunds.
        ordered_invoice_ids = sale_orders.mapped('invoice_ids')\
            .filtered(lambda i: i.state not in ['draft', 'cancel'])\
            .sorted(lambda i: (i.invoice_date, i.id))

        # Get the position of self in other customer invoices and refunds.
        self_index = None
        i = 0
        for invoice in ordered_invoice_ids:
            if invoice.id == self.id:
                self_index = i
                break
            i += 1

        # Get the previous invoices if any.
        previous_invoices = ordered_invoice_ids[:self_index]

        # Get the incoming and outgoing sml between self.invoice_date and the previous invoice (if any) of the related product.
        write_dates = [
            wd for wd in self.invoice_line_ids.mapped('write_date') if wd]
        self_datetime = max(write_dates) if write_dates else None
        last_invoice_datetime = dict()
        for product in self.invoice_line_ids.product_id:
            last_invoice = previous_invoices.filtered(
                lambda inv: product in inv.invoice_line_ids.product_id)
            last_invoice = last_invoice[-1] if len(last_invoice) else None
            last_write_dates = last_invoice and [
                wd for wd in last_invoice.invoice_line_ids.mapped('write_date') if wd]
            last_invoice_datetime[product] = max(
                last_write_dates) if last_write_dates else None

        def _filter_incoming_sml(ml):
            if ml.state == 'done' and ml.location_id.usage == 'customer' and ml.lot_id:
                last_date = last_invoice_datetime.get(ml.product_id)
                if last_date:
                    return last_date <= ml.date <= self_datetime
                else:
                    return ml.date <= self_datetime
            return False

        def _filter_outgoing_sml(ml):
            if ml.state == 'done' and ml.location_dest_id.usage == 'customer' and ml.lot_id:
                last_date = last_invoice_datetime.get(ml.product_id)
                if last_date:
                    return last_date <= ml.date <= self_datetime
                else:
                    return ml.date <= self_datetime
            return False

        incoming_sml = stock_move_lines.filtered(_filter_incoming_sml)
        outgoing_sml = stock_move_lines.filtered(_filter_outgoing_sml)

        # Prepare and return lot_values
        qties_per_lot = defaultdict(lambda: 0)
        if self.move_type == 'out_refund':
            for ml in outgoing_sml:
                qties_per_lot[ml.lot_id] -= ml.product_uom_id._compute_quantity(
                    ml.qty_done, ml.product_id.uom_id)
            for ml in incoming_sml:
                qties_per_lot[ml.lot_id] += ml.product_uom_id._compute_quantity(
                    ml.qty_done, ml.product_id.uom_id)
        else:
            for ml in outgoing_sml:
                qties_per_lot[ml.lot_id] += ml.product_uom_id._compute_quantity(
                    ml.qty_done, ml.product_id.uom_id)
            for ml in incoming_sml:
                qties_per_lot[ml.lot_id] -= ml.product_uom_id._compute_quantity(
                    ml.qty_done, ml.product_id.uom_id)
        lot_values = []
        for lot_id, qty in qties_per_lot.items():
            if float_is_zero(qty, precision_rounding=lot_id.product_id.uom_id.rounding):
                continue
            lot_values.append({
                'product_id' : lot_id.product_id.id,
                'product_name': lot_id.product_id.display_name,
                'quantity': self.env['ir.qweb.field.float'].value_to_html(qty, {'precision': self.env['decimal.precision'].precision_get('Product Unit of Measure')}),
                'uom_name': lot_id.product_uom_id.name,
                'lot_name': lot_id.name,
                # The lot id is needed by localizations to inherit the method and add custom fields on the invoice's report.
                'lot_id': lot_id.id,
                'motor_no': lot_id.motor_no,
                'color': lot_id.color,
                'charger_no': lot_id.charger_no,
                'registration_no': lot_id.registration_no,
                'battery_type':lot_id.battery_type,
                'model_type':lot_id.model_type,                
            })

        return lot_values

    @api.depends('company_id')
    def _perform_compute_action(self):
        for rec in self:
            if rec.company_id:
                if rec.company_id.ird_integ == True:
                    rec.ird_integ = True
                else:
                    rec.ird_integ = False

    copy_count = fields.Integer(
        default=0, string='Print Count', help="used for invoice printcount", store=True)
    bill_post = fields.Boolean(
        string='Sync state', track_visibility='always', default=False)
    bill_data = fields.Char(string='Bill Data', track_visibility='always')
    last_printed = fields.Datetime(string='Last Printed', default=lambda self: fields.datetime.now(),
                                   track_visibility='always')
    ird_integ = fields.Boolean(
        'Connect to IRD', compute='_perform_compute_action')

    @api.model
    def post_invoices_ird(self):
        inv_objs = self.env['account.move'].search(
            [('state', '=', 'posted'), ('move_type', 'in', ('out_invoice', 'out_refund')), ('bill_post', '=', False)])
        if inv_objs:
            for invoice in inv_objs:
                comp_obj = self.env['res.company'].search(
                    [('id', '=', invoice.company_id.id)], limit=1)
                if comp_obj.ird_integ:
                    headers = {'charset': 'utf-8'}
                    if comp_obj.fy_start < invoice.invoice_date < comp_obj.fy_end:
                        fy_yr = comp_obj.fy_prefix
                        if invoice.move_type == 'out_invoice':
                            url = 'https://cbapi.ird.gov.np/api/bill'
                            data = {
                                "username": str(comp_obj.ird_user),
                                "password": str(comp_obj.ird_password),
                                "seller_pan": str(invoice.company_id.vat),
                                "buyer_pan": str(invoice.partner_id.vat),
                                "buyer_name": str(invoice.partner_id.name),
                                "fiscal_year": fy_yr,
                                "invoice_number": str(invoice.name),
                                "invoice_date": nepali_datetime.date.from_datetime_date(invoice.invoice_date).strftime('%Y.%m.%d'),
                                "total_sales": invoice.amount_total,
                                "taxable_sales_vat": invoice.amount_untaxed,
                                "vat": invoice.amount_tax,
                                "excisable_amount": 0,
                                "excise": 0,
                                "taxable_sales_hst": 0,
                                "hst": 0,
                                "amount_for_esf": 0,
                                "esf": 0,
                                "export_sales": 0,
                                "tax_exempted_sales": 0,
                                "isrealtime": True,
                                "datetimeclient": str(datetime.now().isoformat())
                            }
                            try:
                                response = requests.post(
                                    url, json=data, headers=headers)
                                data["password"] = "*****"
                                invoice.bill_data = json.dumps(
                                    data) + str(response)
                                invoice.bill_post = True
                            except:
                                pass
                        elif invoice.move_type == 'out_refund':
                            url = 'https://cbapi.ird.gov.np/api/billreturn'
                            data = {
                                "username": str(comp_obj.ird_user),
                                "password": str(comp_obj.ird_password),
                                "seller_pan": str(invoice.company_id.vat),
                                "buyer_pan": str(invoice.partner_id.vat),
                                "buyer_name": str(invoice.partner_id.name),
                                "fiscal_year": fy_yr,
                                "ref_invoice_number": str(invoice.ref),
                                "credit_note_number": str(invoice.name),
                                "credit_note_date": nepali_datetime.date.from_datetime_date(invoice.invoice_date).strftime('%Y.%m.%d'),
                                "reason_for_return": invoice.ref,
                                "total_sales": invoice.amount_total,
                                "taxable_sales_vat": invoice.amount_untaxed,
                                "vat": invoice.amount_tax,
                                "excisable_amount": 0,
                                "excise": 0,
                                "taxable_sales_hst": 0,
                                "hst": 0,
                                "amount_for_esf": 0,
                                "esf": 0,
                                "export_sales": 0,
                                "tax_exempted_sales": 0,
                                "isrealtime": True,
                                "datetimeclient": str(datetime.now().isoformat())
                            }
                            try:
                                response = requests.post(
                                    url, json=data, headers=headers)
                                data["password"] = "*****"
                                invoice.bill_data = json.dumps(
                                    data) + str(response)
                                invoice.bill_post = True
                            except:
                                pass
                    else:
                        print('Invalid date i.e out of current Fiscal Year.')
                else:
                    print("IRD Disabled in this company")
        else:
            print("All bills posted to IRD")

    @api.depends('amount_total')
    def get_amount_in_words(self):
        amount_in_words = self.currency_id.amount_to_text(self.amount_total)
        return amount_in_words
    # Devnagiri Style
    @api.depends('amount_total')
    def get_amount_in_words_devnagiri(self):
        amount_in_words = num2words(self.amount_total, lang="en_IN").title()
        return amount_in_words
    def nepali_date_invoice(self):
        nepali_invoice_date= nepali_datetime.date.from_datetime_date(self.invoice_date).strftime('%Y/%m/%d')
        return nepali_invoice_date

class ResPartnerInherited(models.Model):
    _inherit = 'res.partner'

    @api.onchange('vat')
    def _valid_pan(self):
        if self.vat:
            if ((len(self.vat) == 0 or len(self.vat) == 9) and self.vat[0:].isdigit() == True):
                pass
            else:
                raise ValidationError(_('Invalid Pan Number'))
