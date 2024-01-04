from odoo import models, fields,api
import re
from odoo.exceptions import ValidationError
import logging
_logger = logging.getLogger(__name__)


class Contacts(models.Model):
    _inherit = "res.partner"

    @api.constrains('mobile')
    def _check_mobile(self):
        for rec in self:
            if rec.mobile:
                if not rec.mobile.isdigit():
                    raise ValidationError("Mobile Number Must Contain Only Numbers")
                if len(rec.mobile)!=10:
                    raise ValidationError("Enter Valid Mobile Number")

            




                
