from odoo import api, fields, models
from datetime import datetime

class SaleSubscriptionCloseReasonWizard(models.TransientModel):
    _inherit = "sale.subscription.close.reason.wizard"


    def set_close(self):
        res = super().set_close()

        #Override Closing Date
        self.ensure_one()
        sale_order = self.env['sale.order'].browse(self.env.context.get('active_id'))
        sale_order.end_date = datetime.now().date()

        #Update Partner Record
        if not sale_order.change_plan:
            partner_id = sale_order.partner_id
            partner_id.update({
                'previous_member_number':sale_order.member_number,
                'active':False,
                'member_number':False,
                'closing_date': datetime.now().date()
            })
            for child in partner_id.child_ids:
                child.update({
                    'active':False, 
                })
        return res