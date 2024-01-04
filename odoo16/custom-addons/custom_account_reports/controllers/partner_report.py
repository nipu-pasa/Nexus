from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager


class PortalAccount(CustomerPortal):

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        values['statement_count'] = 1
        return values
    
    @http.route('/account/partner_report',type='http', auth="user", website=True)
    def partner_statements(self):
        company = request.env.company
        if not request.env.user.has_group('base.group_portal'):
            return {}
        else:
            statement_vals = request.env['report.account.partner.report'].partner_detailed_transactions(request.env.user.partner_id)
            values= self._prepare_portal_layout_values()
            values.update({'data':statement_vals})

            return request.render("custom_account_reports.partner_custom_report_portal", values)