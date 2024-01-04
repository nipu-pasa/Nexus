from odoo import models,fields,api
import logging
_logger = logging.getLogger(__name__)


class HelpdeskTicket(models.Model):
    _inherit='helpdesk.ticket'

    @api.onchange('team_id')
    def _onchange_team_id(self):
        if self.team_id:
            return {'domain': {'user_id': [('id', 'in', self.team_id.visibility_member_ids.ids)]}}
        else:
            return {'domain': {'user_id': []}}
        
        
    def _compute_user_and_stage_ids(self):
        res=super(HelpdeskTicket,self)._compute_user_and_stage_ids()
        for ticket in self.filtered(lambda ticket: ticket.team_id):
            ticket.user_id=False
        return res
           


          
