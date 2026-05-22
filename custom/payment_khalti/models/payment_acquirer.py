# -*- encoding: utf-8 -*-
from odoo import fields, models, _


class PaymentProvider(models.Model):
    _inherit = 'payment.provider'
    
    code = fields.Selection(
        selection_add=[('khalti', 'khalti')], 
        ondelete={'khalti': 'set default'}
    )
    khalti_key_public = fields.Char(
        string='Key Public', groups='base.group_user')
    khalti_key_secret = fields.Char(
        string='Key Secret', groups='base.group_user')

    def _get_khalti_urls(self, environment):
        """ Returns the Khalti URLs based on the environment (production or development). """
        if environment == 'enabled':
            return {'khalti_form_url': "https://khalti.com/api/v2/epayment/initiate/"}
        else:
            return {'khalti_form_url': "https://a.khalti.com/api/v2/epayment/initiate/"}

    def _get_default_payment_method_id(self):
        """
        Return the default payment method for Khalti.
        """
        self.ensure_one()
        if self.code != 'khalti':
            return super()._get_default_payment_method_id()
        return self.env.ref('payment_khalti.payment_method_khalti').id
