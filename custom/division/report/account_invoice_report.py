from odoo import api, fields, models
import logging
from odoo.tools import SQL
_logger = logging.getLogger(__name__)


class AccountInvoiceReport(models.Model):
    _inherit = "account.invoice.report"

    division_id = fields.Many2one(comodel_name="res.division", string="Brand")
    
    def _select(self) -> SQL:
        return SQL("%s, move.division_id as division_id", super()._select())


    @api.model
    def _group_by(self):
        group_by_str = str(super()._group_by())
        group_by_str += ", move.division_id"
        return group_by_str