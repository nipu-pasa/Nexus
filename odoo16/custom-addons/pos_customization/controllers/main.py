from odoo import http

class POSRpcCall(http.Controller):

    @http.route("/pos/rpc/employee", auth="user", type="json")
    def pos_employee(self, **kw):
        result = http.request.env['hr.employee'].search_read([('active','=',True)])
        return result