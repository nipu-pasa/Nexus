from odoo import models, fields, api

class AccountReport(models.AbstractModel):
    _inherit = 'account.report'

    filter_division = fields.Boolean(string="Division")



    def _init_filter_division(self, options, previous_options=None):
        options['division'] = True
        user_divs = list(map(int, self.env.user.division_ids.ids))
        prev = previous_options or {}
        options['division_ids'] = list(prev.get('division_ids', user_divs))
        options['user_division_ids'] = user_divs



    @api.model
    def _get_options_division_domain(self, options):
        ids_ = options.get('division_ids') or []
        return [('division_id', 'in', [int(i) for i in ids_])] if ids_ else []
    
    def _get_options_domain(self, options, date_scope):
        domain = super()._get_options_domain(options, date_scope)
        return domain + self._get_options_division_domain(options)
    

    def _init_options_division(self, options, previous_options=None):
        options['division'] = True

        user_divs = list(map(int, self.env.user.division_ids.ids))
        options['user_division_ids'] = user_divs

        options['division_ids'] = previous_options and previous_options.get('division_ids') or []
        selected_division_ids = [int(division) for division in options['division_ids']]
        selected_divisions = selected_division_ids and self.env['res.division'].browse(selected_division_ids) or self.env['res.division']
        options['selected_division_ids'] = selected_divisions.mapped('name')
