from odoo import api, fields, models, _


class account_bank_statement_line(models.Model):

    _inherit = 'account.bank.statement.line'

    @api.model
    def default_get(self, default_fields):
        res = super(account_bank_statement_line, self).default_get(default_fields)
        division_id = False
        if self._context.get('division_id'):
            division_id = self._context.get('division_id')
        elif self.env.user.division_id:
            division_id = self.env.user.division_id.id
        res.update({
            'division_id' : division_id
        })
        return res

    division_id = fields.Many2one('res.division', string='Division')

