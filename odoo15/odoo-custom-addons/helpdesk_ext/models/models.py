from datetime import timedelta

from odoo import api, fields, models, _
from odoo.addons.base.models.res_partner import WARNING_MESSAGE, WARNING_HELP
from odoo.tools.float_utils import float_round
from datetime import datetime
import logging
_logger = logging.getLogger(__name__)


class JobTicketLine(models.Model):
    _name = 'job.ticket.line'
    
    job_ticket_id = fields.Many2one('helpdesk.ticket')


class HelpdeskTicketPrint(models.Model):

    _inherit = 'helpdesk.ticket'

    def print_ticket(self):
        return self.env.ref('helpdesk_ext.report_helpdesk_ticket_print').report_action(self)

    def print_ticket_jp(self):
        return self.env.ref('helpdesk_ext.report_helpdesk_ticket_print_jp').report_action(self)

    def print_ticket_jobcard(self):
        return self.env.ref('helpdesk_ext.report_helpdesk_ticket_print_jobcard').report_action(self)

    cust_obs = fields.Char(string="Notes")
    eng_obs = fields.Char(string="Engineer's Observations")
    seq_name = fields.Char(string="Job Card ID", readonly=True,
                           required=True, copy=False, default='New')
    is_job_card = fields.Boolean("Is Job Card")
    is_decision = fields.Boolean("Show Decision")
    dealer_id = fields.Many2one("res.partner", string="Dealers/Retailers Name")
    battery_sn = fields.Char("Battery SN")
    battery_type_id = fields.Char(string="Battery Type")
    battey_remarks = fields.Html("Remarks")
    b_out_date = fields.Date("Out Date")
    b_in_date = fields.Date("In Date", default=datetime.today())
    b_ok = fields.Char("Battey OK")

    vehicle_no = fields.Char("Vehicle No/UPS Voltage")
    free_replacement = fields.Char("Free Replacement")
    reject_remarks = fields.Char("Rejected Reason")

    old_b_sn = fields.Char("Old Battery S.N.")
    new_lot_id = fields.Many2one('stock.production.lot', string='New Serial Number',
                                 help="Lot/Serial number concerned by the ticket", domain="[('product_id', '=', product_id)]")
    new_b_sn = fields.Char("New Battery S.N.")
    dealer_sales_date = fields.Date("Dealer Sales Date")
    job_card_date = fields.Date("Date", default=datetime.today())
    company_sales_date = fields.Date("Company Sales Date")

    sb_no = fields.Char("S.B. No.")
    sr_no = fields.Char("S.R. No.")
    ok = fields.Boolean("OK")
    notok = fields.Boolean("Not OK")
    motor = fields.Selection([
        ('ok', 'Ok'),
        ('not_ok', 'Not Ok')
    ],"Motor")
    motor_drive = fields.Selection([
        ('ok', 'Ok'),
        ('not_ok', 'Not Ok')
    ],"Motor Drive")
    harness = fields.Selection([
        ('ok', 'Ok'),
        ('not_ok', 'Not Ok')
    ],"Harness")
    peripherals = fields.Selection([
        ('ok', 'Ok'),
        ('not_ok', 'Not Ok')
    ],"Peripherals")
    dashboard = fields.Selection([
        ('ok', 'Ok'),
        ('not_ok', 'Not Ok')
    ],"Dashboard")
    steering = fields.Selection([
        ('ok', 'Ok'),
        ('not_ok', 'Not Ok')
    ],"Steering")
    suspension = fields.Selection([
        ('ok', 'Ok'),
        ('not_ok', 'Not Ok')
    ],"Suspension")
    drive_train = fields.Selection([
        ('ok', 'Ok'),
        ('not_ok', 'Not Ok')
    ],"Drive Train")


    bv_type = fields.Selection(
        [('4wheel', '4 Wheeler'), ('2wheel', '2 Wheeler'), ('ericksha', 'Ericksha'),
         ('inverter', 'Inverter'), ('solar', 'Solar')])

    job_ticket_line = fields.One2many('job.ticket.line', 'job_ticket_id')

    @api.model
    def create(self, vals):
        if vals.get('is_job_card'):
            if vals.get('seq_name', 'New') == 'New':
                vals['seq_name'] = self.env['ir.sequence'].next_by_code(
                    'job.card.sequence') or 'New'
        result = super(HelpdeskTicketPrint, self).create(vals)
        return result
