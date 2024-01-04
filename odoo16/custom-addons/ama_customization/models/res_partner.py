from odoo import models,fields,api
from odoo.exceptions import ValidationError
import logging
_logger = logging.getLogger(__name__)


class Partner(models.Model):
    """ @inherit contacts @model to make email field unique"""

    _inherit = ["res.partner"]

    @api.constrains('email')
    def _check_email(self):
        for rec in self:
            if rec.email:
                test = self.env['res.partner'].search([('email', '=', rec.email)])
                if len(test) > 1:
                    raise ValidationError("email must be unique")