# -*- coding: utf-8 -*-
import logging
import json
import requests
from requests.exceptions import ConnectionError, HTTPError

from odoo import http, _
from odoo.http import request
from odoo.exceptions import ValidationError
from odoo.tools import html_escape

_logger = logging.getLogger(__name__)


class KhaltiController(http.Controller):
    """ Handles the redirection back from the payment gateway to the merchant site """

    _return_url = '/payment/khalti/return'

    @http.route(_return_url, type='http', auth='public', methods=['GET', 'POST'], website=True, csrf=False, save_session=False)
    def handle_khalti_return(self, **data):
        """ Handle Khalti payment return. """
        if not data:
            pass
        else:
            try:
                notification_data = self._validate_pidx_data_authenticity(
                    **data)
            except ValidationError:
                _logger.exception(
                    "could not verify the origin of the PIDX; discarding it")
            else:
                request.env['payment.transaction'].sudo()._handle_feedback_data(
                    'khalti', data
                )
        return request.redirect('/shop/confirmation')

    def _validate_pidx_data_authenticity(self, **data):
        tx_sudo = request.env['payment.transaction'].sudo()._get_tx_from_feedback_data(
            'khalti', data
        )
        if 'pidx' not in data:
            tx_sudo._log_message_on_linked_documents(_(
                "The status of transaction with reference %(ref)s was not synchronized because the "
                "'Payment data transfer' option is not enabled on the Khalti dashboard.",
                ref=tx_sudo.reference,
            ))
            raise ValidationError(
                "Khalti: PIDX are not enabled; cannot verify data origin")
        else:
            provider_sudo = tx_sudo.provider_id
            if not provider_sudo.khalti_key_secret:
                record_link = f'<a href=# data-oe-model=payment.provider ' \
                              f'data-oe-id={provider_sudo.id}>{html_escape(provider_sudo.name)}</a>'
                tx_sudo._log_message_on_linked_documents(_(
                    "The status of transaction with reference %(ref)s was not synchronized because "
                    "the Secret Code is not configured on the provider %(acq_link)s.",
                    ref=tx_sudo.reference, acq_link=record_link
                ))
                raise ValidationError(
                    "Khalti: The Secret Code is not set; cannot verify data origin")
            else:
                if provider_sudo.state == 'enabled':
                    url = "https://khalti.com/api/v2/epayment/lookup/"
                else:
                    url = "https://a.khalti.com/api/v2/epayment/lookup/"
                headers = {
                    'Authorization': 'Key ' + provider_sudo.khalti_key_secret,
                    'Content-Type': 'application/json',
                }
                payload = {
                    "pidx": data.get('pidx')
                }
                try:                    
                    response = requests.post(url, json=payload, headers=headers)
                    response.raise_for_status()
                except (ConnectionError, HTTPError):
                    raise ValidationError(
                        "Khalti: Encountered an error when verifying pidx origin")
                else:
                    notification_data = self._parse_pidx_validation_response(
                        response.text)
                    if notification_data is None:
                        raise ValidationError(
                            "Khalti: The PIDX origin was not verified by Khalti")
        return notification_data

    @staticmethod
    def _parse_pidx_validation_response(response_content):
        try:
            notification_data = json.loads(response_content)
            if notification_data.get('status') == 'Completed':
                return notification_data
            return None
        except json.JSONDecodeError:
            return None
