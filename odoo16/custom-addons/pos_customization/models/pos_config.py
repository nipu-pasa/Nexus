from odoo import fields, models

class PosConfig(models.Model):
    _inherit = "pos.config"

    session_timeout = fields.Integer(string="Session Timeout")
    is_service_by = fields.Boolean(string="Is Service ?")
