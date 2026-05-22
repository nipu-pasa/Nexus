from odoo import api, fields, models

class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"


    auto_sync = fields.Boolean(string="Auto Sync", default=False, help="Enable automatic synchronization with System")
    sync_b_url = fields.Char(string="URL", help="e.g. https://b.example.com")
    sync_b_db = fields.Char(string="Database")
    sync_b_login = fields.Char(string="Login (email/username)")
    sync_b_api_key = fields.Char(string="API Key", password=True)


    def _get_param(self, key, default=None):
        return self.env['ir.config_parameter'].sudo().get_param(key, default)

    def _set_param(self, key, value):
        self.env['ir.config_parameter'].sudo().set_param(key, value or "")

    @api.model
    def get_values(self):
        res = super().get_values()
        ICP = self.env['ir.config_parameter'].sudo()
        res.update(
            auto_sync=ICP.get_param("sync_b.auto_sync", ""),
            sync_b_url=ICP.get_param("sync_b.url", ""),
            sync_b_db=ICP.get_param("sync_b.db", ""),
            sync_b_login=ICP.get_param("sync_b.login", ""),
            sync_b_api_key=ICP.get_param("sync_b.api_key", ""),
        )
        return res

    def set_values(self):
        super().set_values()
        self._set_param("sync_b.auto_sync", self.auto_sync)
        self._set_param("sync_b.url", self.sync_b_url)
        self._set_param("sync_b.db", self.sync_b_db)
        self._set_param("sync_b.login", self.sync_b_login)
        self._set_param("sync_b.api_key", self.sync_b_api_key)
