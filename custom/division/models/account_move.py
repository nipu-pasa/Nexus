
from odoo import api, fields, models, _
from odoo.exceptions import UserError


class AccountMove(models.Model):
    _inherit = 'account.move'



    @api.model
    def default_get(self, default_fields):
        res = super(AccountMove, self).default_get(default_fields)
        division_id = False

        if self._context.get('division_id'):
            division_id = self._context.get('division_id')
        elif self.env.user.division_id:
            division_id = self.env.user.division_id.id
        res.update({
            'division_id' : division_id
        })
        return res

    

    @api.onchange('division_id')
    def _onchange_division_id(self):
        selected_division = self.division_id
        if selected_division:
            user_id = self.env['res.users'].browse(self.env.uid)
            user_division = user_id.sudo().division_id
            if user_division and user_division.id != selected_division.id:
                raise UserError("Please select active Division only. Other may create the Multi Division issue. \n\ne.g: If you wish to add other Division then Switch Division from the header and set that.") 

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


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    division_id = fields.Many2one('res.division', string="Division",related="move_id.division_id",store=True)


    @api.model
    def default_get(self, default_fields):
        res = super(AccountMoveLine, self).default_get(default_fields)
        division_id = False

        if self._context.get('division_id'):
            division_id = self._context.get('division_id')
        elif self.env.user.division_id:
            division_id = self.env.user.division_id.id

        if self.move_id.division_id :
            division_id = self.move_id.division_id.id
        res.update({'division_id' : division_id})
        return res

