from odoo import models, fields, api, _


class ApiKeys(models.Model):
    _name = 'api.keys'
    _description = 'API Keys'

    name = fields.Char(string='Name', required=True)
    key = fields.Char(string='API Key', required=True)
    api_calls = fields.One2many(
        'api.call.log', 'api_key_id', string='API Calls')

    def log_api_call(self, ip_address, request_method, endpoint, request_params, response_status, response_content, user_info=None, error_details=None):
        """
        Log an API call with detailed information.

        :param ip_address: IP address of the API caller.
        :param request_method: HTTP request method (e.g., GET, POST).
        :param endpoint: API endpoint URL.
        :param request_params: Request parameters or payload.
        :param response_status: HTTP response status code.
        :param response_content: Response content or data.
        :param user_info: User-related information (optional).
        :param error_details: Error details (optional).
        """
        self.ensure_one()
        log_vals = {
            'api_key_id': self.id,
            'ip_address': ip_address,
            'request_method': request_method,
            'endpoint': endpoint,
            'request_params': request_params,
            'response_status': response_status,
            'response_content': response_content,
        }
        if user_info:
            log_vals['user_info'] = user_info
        if error_details:
            log_vals['error_details'] = error_details

        self.env['api.call.log'].sudo().create(log_vals)


class ApiCallLog(models.Model):
    _name = 'api.call.log'
    _description = 'API Call Log'

    api_key_id = fields.Many2one('api.keys', string='API Key', required=True, ondelete='cascade')
    ip_address = fields.Char(string='IP Address', index=True)
    timestamp = fields.Datetime(
        string='Timestamp', default=fields.Datetime.now, index=True)
    request_method = fields.Char(string='Request Method', index=True)
    endpoint = fields.Char(string='Endpoint')
    request_params = fields.Text(string='Request Parameters')
    response_status = fields.Char(string='Response Status')
    response_content = fields.Text(string='Response Content')
    user_info = fields.Char(
        string='User Info', help='User-related information')
    error_details = fields.Text(
        string='Error Details', help='Details of any errors encountered')
