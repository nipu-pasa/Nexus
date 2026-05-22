from odoo import models, fields, api, _
from odoo.exceptions import UserError


class TaxBracket(models.Model):
    _name = 'tax.bracket'
    _description = 'Tax Bracket Configuration'

    is_highest_bracket = fields.Boolean('Is Highest Bracket?', default=False)
    tax_slab_id = fields.Many2one('tax.slab', 'Tax Slab', required=True)
    threshold = fields.Float(string='Max Threshold', required=True)
    bracket_selection = fields.Selection(
        [
            ('0.01', '1% (SST)'),
            ('0.10', '10% (TDS)'),
            ('0.20', '20% (TDS)'),
            ('0.30', '30% (TDS)'),
            ('0.36', '36% (TDS)'),
            ('0.39', '39% (TDS)')
        ], string="Bracket", required=True)

    @api.constrains('is_highest_bracket')
    def _check_is_highest_bracket(self):
        """Ensure only one tax bracket is marked as the highest for each tax slab."""
        for bracket in self:
            count = self.env['tax.bracket'].search_count(
                [('is_highest_bracket', '=', True), ('tax_slab_id', '=', bracket.tax_slab_id.id)])
            if count > 1:
                raise UserError(
                    _('Only one tax bracket can be marked as the highest for each tax slab.'))

    @api.constrains('bracket_selection')
    def _check_bracket_selection(self):
        """Ensure no duplicate tax brackets with the same bracket are allowed in a tax slab."""
        for bracket in self:
            count = self.env['tax.bracket'].search_count(
                [('bracket_selection', '=', bracket.bracket_selection), ('tax_slab_id', '=', bracket.tax_slab_id.id)])
            if count > 1:
                raise UserError(
                    _('Duplicate tax brackets with the same bracket are not allowed in a tax slab.'))


class TaxSlab(models.Model):
    _name = 'tax.slab'
    _description = 'Tax Slab Configuration'

    name = fields.Char('Name', required=True)
    marital_status = fields.Selection(
        [('single', 'Single'), ('couple', 'Couple')], string='Marital Status', required=True)
    is_active = fields.Boolean('Is Active?', default=False)
    date_from = fields.Date('Effective Date')
    date_to = fields.Date('End Date')
    tax_bracket_ids = fields.One2many(
        'tax.bracket', 'tax_slab_id', 'Tax Brackets', required=True)

    @api.constrains('is_active')
    def _check_is_active(self):
        """Ensure only one active tax slab is allowed for each marital status."""
        count = self.search_count(
            [('is_active', '=', True), ('marital_status', '=', self.marital_status)])
        if count > 1:
            raise UserError(
                _('Only one active tax slab is allowed for each marital status.'))
