# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
import xmlrpc.client

class ApiConfig(models.Model):
    _name = 'api.config'
    _description = 'API Configuration'
    _inherit = ['mail.thread']

    name = fields.Char(string='Name', required=True, tracking=True)
    url = fields.Char(string='URL', required=True, tracking=True)
    database = fields.Char(string='Database', required=True, tracking=True)
    login = fields.Char(string='Login', required=True, tracking=True)
    api_key = fields.Char(string='API Key', required=True, tracking=True)
    active = fields.Boolean(default=True, tracking=True)
    client_id = fields.Integer(default=0, tracking=True)

    @api.constrains('client_id')
    def _check_client_id(self):
        """Ensure Client ID exists."""
        if self.client_id < 1:
            raise ValidationError(_("Please Choose correct client ID."))
            
    @api.constrains('active')
    def _check_single_active_record(self):
        """Ensure only one active record exists."""
        if self.active:
            active_records = self.search_count([('active', '=', True)])
            if active_records > 1:
                raise ValidationError(_("Only one active record is allowed at a time."))

    def test_connection(self):
        """Test connection to the external API server."""
        self.ensure_one()
        url, db, username, password = (
            self.url,
            self.database,
            self.login,
            self.api_key
        )
        try:
            # Connect to the XML-RPC server
            common = xmlrpc.client.ServerProxy('{}/xmlrpc/2/common'.format(url))
            # Authenticate
            uid = common.authenticate(db, username, password, {})
            if uid:
                # Successful connection
                return self.display_notification(_('Connection Successful'), _('Successfully connected to the API server.'), 'info')
            else:
                # Failed authentication
                return self.display_notification(_('Connection Failed'), _('Failed to connect. Please check the credentials.'), 'danger')
        except Exception as e:
            # Error handling
            return self.display_notification(_('Error'), _('Failed to establish connection. Please try again later.'), 'warning')

    def display_notification(self, title, message, notification_type='info'):
        """Display notification."""
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': title,
                'message': message,
                'sticky': False,
                'type': notification_type
            }
        }
