# Part of BrowseInfo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _


class AccountJournal(models.Model):
    _inherit = 'account.journal'

    
    @api.model_create_multi
    def default_get(self, default_fields):
        res = super(AccountJournal, self).default_get(default_fields)
        if self.env.user.division_id:
            res.update({
                'division_id' : self.env.user.division_id.id or False
            })
        return res

    division_id = fields.Many2one('res.division', string="Division", required=True,domain="[('id', 'in', allowed_division_ids)]")
    allowed_division_ids = fields.Binary(
        string="Allowed Divisions", 
        compute='_compute_allowed_division_ids',
        )

    @api.depends('company_id')
    @api.depends_context('company','uid')
    def _compute_allowed_division_ids(self):
        user_allowed_divisions = self.env.user.division_ids
        for template in self:        
            if user_allowed_divisions: 
                template.allowed_division_ids = user_allowed_divisions.ids
            else:
                divisions = self.env['res.division'].search([])
                template.allowed_division_ids = divisions.ids






    