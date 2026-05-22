import json
import logging
import requests

from urllib.parse import urljoin

from odoo import models, fields, _
from odoo.exceptions import ValidationError, UserError

from odoo.tools.float_utils import float_repr, float_round

from odoo.addons.payment_khalti.controllers.main import KhaltiController
from odoo.addons.payment_khalti.const import PAYMENT_STATUS_MAPPING

_logger = logging.getLogger(__name__)


class PaymentTransaction(models.Model):
    _inherit = 'payment.transaction'

    khalti_pidx = fields.Char(string="Khalti PIDX")

    def _get_specific_rendering_values(self, processing_values):
        """
        Override to provide specific rendering values for Khalti transactions.
        """
        res = super()._get_specific_rendering_values(processing_values)
        if self.provider_code != 'khalti':
            return res

        base_url = self.provider_id.get_base_url()
        return_url = urljoin(base_url, KhaltiController._return_url)
        api_url = self.provider_id._get_khalti_urls(
            self.provider_id.state)['khalti_form_url']

        payload = json.dumps({
            "return_url": return_url,
            "website_url": base_url,
            "amount": float_repr(float_round(self.amount, 2) * 100, 0),
            "purchase_order_id": self.reference,
            "purchase_order_name": f"{self.company_id.name}: {self.reference}",
            "customer_info": {
                "name": self.partner_name,
                "email": self.partner_email
            },
        })

        headers = {
            'Authorization': 'Key ' + self.provider_id.khalti_key_secret,
            'Content-Type': 'application/json',
        }

        try:
            response = requests.post(api_url, headers=headers, data=payload)
            response.raise_for_status()

            response_json = response.json()

            if 'payment_url' not in response_json or 'pidx' not in response_json:
                raise UserError(
                    "Payment URL or pidx missing from Khalti's response")

            rendering_values = {
                "api_url": response_json.get('payment_url'),
                "pidx": response_json.get('pidx'),
            }

            return rendering_values

        except requests.exceptions.HTTPError as http_err:
            if response.status_code == 401:
                raise UserError(
                    "Authentication failed with Khalti: Invalid token or credentials.")
            elif response.status_code == 404:
                raise UserError(
                    "Khalti API endpoint not found. Please verify the pidx or API URL.")
            else:
                raise UserError(f"HTTP error occurred: {str(http_err)}")

        except requests.exceptions.RequestException as req_err:
            raise UserError(f"Error connecting to Khalti: {str(req_err)}")

        except json.JSONDecodeError:
            raise UserError("Failed to parse the response from Khalti.")

        except Exception as e:
            raise UserError(f"An unexpected error occurred: {str(e)}")

    def _get_tx_from_feedback_data(self, provider, data):
        """
        Override to verify data from Khalti and find the related transaction record.
        """
        tx = super()._get_tx_from_feedback_data(provider, data)
        if provider != 'khalti':
            return tx

        reference = data.get('purchase_order_id')
        if not reference:
            raise ValidationError(
                "Khalti: " + _("Missing purchase order reference in the feedback data."))

        transaction = self.search(
            [('reference', '=', reference), ('provider_code', '=', 'khalti')])

        if not transaction:
            raise ValidationError(
                "Khalti: " +
                _("No transaction found matching reference %s.", reference)
            )

        if len(transaction) > 1:
            _logger.warning(
                "Khalti: Multiple transactions found for reference %s", reference)

        return transaction[0]

    def _process_feedback_data(self, data):
        """
        Override to process feedback data from Khalti.
        """
        super()._process_feedback_data(data)
        if self.provider_code != 'khalti':
            return

        txn_id = data.get('tidx')
        khalti_pidx = data.get('pidx')
        if not all((txn_id, khalti_pidx)):
            raise ValidationError(
                "Khalti: " + _(
                    "Missing value for txn_id (%(txn_id)s) or khalti_pidx (%(khalti_pidx)s).",
                    txn_id=txn_id, khalti_pidx=khalti_pidx
                )
            )

        self.provider_reference = txn_id
        self.khalti_pidx = khalti_pidx

        payment_status = data.get('status')

        if not payment_status:
            raise ValidationError(
                "Khalti: " + _("Missing payment status in feedback data."))

        if payment_status in PAYMENT_STATUS_MAPPING['pending']:
            self._set_pending()
        elif payment_status in PAYMENT_STATUS_MAPPING['done']:
            self._set_done()
            self._reconcile_after_done()
            # self._process_kaspersky_gifts()
        elif payment_status in PAYMENT_STATUS_MAPPING['cancel']:
            self._set_canceled()
        else:
            _logger.info(
                "received data with invalid payment status: %s", payment_status)
            self._set_error(
                "Khalti: " +
                _("Received data with invalid payment status: %s", payment_status)
            )

    # def _process_kaspersky_gifts(self):
    #     """Process Kaspersky gift codes for qualified sales orders."""
    #     kasper_products = self.env['product.product'].sudo().search([
    #         ('tracking', '=', 'serial'),
    #         ('name', 'ilike', 'Kaspersky'),
    #         ('default_code', 'not ilike', '-Box'),
    #         '|', '|', '|',
    #         ('default_code', 'ilike', 'KS-'),
    #         ('default_code', 'ilike', 'KP-'),
    #         ('default_code', 'ilike', 'KPR-'),
    #         ('default_code', 'ilike', 'KVPN-')
    #     ])
    #     for order in self.sale_order_ids:
    #         for line in order.order_line.filtered(lambda l: l.product_id in kasper_products):
    #             ref_id = self.env['kasper.gift.code'].sudo().search([
    #                 ('prod_code', '=', line.product_id.default_code),
    #                 ('responsible_dealer_id', '=', 20375),
    #                 ('code_sent', '=', False),
    #                 ('state', '=', 'not_redeem')
    #             ], limit=1)
    #             if ref_id:
    #                 self._create_subscription(line, ref_id)

    # def _create_subscription(self, line, ref_id):
    #     """Create wallet subscription for Kaspersky gifts."""
    #     default_code = ref_id.product_id.default_code
    #     devices = '1 Device' if '1D' in default_code else '3 Devices' if '3D' in default_code else ''
    #     years = '1 Year' if '1Y' in default_code else '3 Years' if '3Y' in default_code else ''
    #     for qty in range(int(line.product_uom_qty)):
    #         subscription_vals = {
    #             'name': self.partner_id.name,
    #             'email': self.partner_id.email,
    #             'mobile': self.partner_id.mobile,
    #             'partner_id': self.partner_id.id,
    #             'key_id': ref_id.id,
    #             'device_no': devices,
    #             'valid_year': years,
    #             'transaction_id': f"{self.provider_reference}_{line.id}_{qty + 1}",
    #             'amount_paid': line.price_unit,
    #             'has_so': True,
    #         }

    #         if not self.env['wallet.subscription.details'].sudo().search([
    #             '|',
    #             ('transaction_id', '=', subscription_vals['transaction_id']),
    #             ('key_id', '=', ref_id.id)
    #         ], limit=1):
    #             user = self.env['res.users'].sudo().browse(20375)
    #             self.env.user.sudo().write({'company_ids': [(4, 20)]})
    #             subscription = self.env['wallet.subscription.details'].with_user(
    #             user).create(subscription_vals)
    #             for order in self.sale_order_ids:
    #                 order.wallet_subscription_id = subscription.id
    #             ref_id.write({'code_sent': True})
    #             self._send_subscription_email(subscription)

    # def _send_subscription_email(self, subscription):
    #     """Send subscription email to the customer."""
    #     template = self.env.ref(
    #         'kasper_api.email_template_ewallet_subscription')
    #     if template:
    #         self.env['mail.template'].sudo().browse(
    #             template.id).send_mail(subscription.id, force_send=True)
