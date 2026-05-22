from odoo import api, fields, models, _
import logging

_logger = logging.getLogger(__name__)


class AccountMove(models.Model):
    _inherit = 'account.move'

    skip_in_ird_report = fields.Boolean(string='Skip in IRD Report', default=False, help="If checked, this move will be skipped in IRD VAT Return Report.")