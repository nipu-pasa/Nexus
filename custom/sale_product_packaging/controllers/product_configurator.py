from odoo import http
from odoo.http import request
# from odoo.addons.sale.controllers.product_configurator import SaleProductConfiguratorController
# import logging
# _logger = logging.getLogger(__name__)

class SaleProductPackagingController(http.Controller):
    
    @http.route('/sale_product_packaging/get_packaging', type='json', auth='user')
    def get_packaging(self, product_tmpl_id):
        packaging_recs = request.env['product.packaging'].search([
            ('product_id.product_tmpl_id', '=', int(product_tmpl_id))
        ])
        return {
            'product_packaging_id': packaging_recs[:1].id if packaging_recs else False,
            'packaging_options': [
                {
                    'id': pkg.id,
                    'name': pkg.name,
                    'qty': pkg.qty,
                }
                for pkg in packaging_recs
            ]
        }

