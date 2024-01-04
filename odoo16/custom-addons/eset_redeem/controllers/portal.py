# -*- coding: utf-8 -*-

from odoo import http
from odoo.http import request
from odoo.tools.translate import _
from odoo.addons.portal.controllers import portal
from odoo.addons.portal.controllers.portal import pager as portal_pager


class CustomerPortal(portal.CustomerPortal):

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        if 'redeem_count' in counters:

            subscription_details = request.env['subscription.details'].search([
                ('partner_id', '=', request.env.user.partner_id.id),
                ('key_id.state', '=', 'redeem')
            ])

            unique_key_ids = set(form.key_id.id for form in subscription_details)
            count = len(unique_key_ids)

            values['redeem_count'] = (
                count if request.env['subscription.details'].check_access_rights('read', raise_exception=False)
                else 0
            )

        return values

    def _redeem_get_page_view_values(self, redeem, access_token, **kwargs):
        values = {
            'page_name': 'My Redeem',
            'application': redeem,
        }
        return self._get_page_view_values(redeem, access_token, values, 'my_redeem_history', False, **kwargs)

    @http.route(['/my/redeem', '/my/redeem/page/<int:page>'], type='http', auth="user", website=True)
    def my_redeem(self, page=1, date_begin=None, date_end=None, sortby=None, filterby='all', search=None, groupby='none', search_in='content', **kw):
        values = self._prepare_portal_layout_values()
        # default sort by value
        if not sortby:
            sortby = 'date'

        # pager
        domain = [('partner_id', '=', request.env.user.partner_id.id),
                  ('key_id.state', '=', 'redeem')]
        subscription_details = request.env['subscription.details'].search([
            ('partner_id', '=', request.env.user.partner_id.id),
            ('key_id.state', '=', 'redeem')
        ])
        unique_key_ids = set(form.key_id.id for form in subscription_details)
        redeem_count = len(unique_key_ids)
        pager = portal_pager(
            url="/my/redeem",
            total=redeem_count,
            page=page,
            step=self._items_per_page
        )

        redeems = request.env['subscription.details'].search(
            domain, limit=self._items_per_page, offset=pager['offset'], order='create_date DESC')

        # Create a set to store unique key_id values
        unique_key_ids = set()

        # Filter out records with duplicate key_id values
        filtered_redeems = request.env['subscription.details']
        for redeem in redeems:
            if redeem.key_id.id not in unique_key_ids:
                unique_key_ids.add(redeem.key_id.id)
                filtered_redeems += redeem

        request.session['my_redeem_history'] = filtered_redeems.ids[:100]

        values.update({
            'redeems': filtered_redeems,
            'page_name': 'My Redeem',
            'default_url': '/my/redeem',
            'pager': pager,
        })
        return request.render("eset_redeem.portal_redeem_view", values)
