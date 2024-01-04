from odoo import fields, models, _

class LeaveAllocationCustom(models.Model):    
    _name = 'leave.allocation.custom'
    _description = 'Custom Leave Allocation'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    
    name = fields.Char('Name')
    leave_type_id = fields.Many2one('hr.leave.type', string="Leave Type")
    custom_date_ids = fields.One2many('custom.date', 'leave_alloc_cust_id', string="Custom Dates")

    
class CustomDate(models.Model):
    _name = 'custom.date'
    _description = 'Custom Date'
    
    leave_alloc_cust_id = fields.Many2one('leave.allocation.custom')
    month = fields.Selection(
            [('1', 'Janurary'),
            ('2', 'Feburary'),
            ('3','March'),
            ('4','April'),
            ('5','May'),
            ('6','June'),
            ('7','July'),
            ('8','August'),
            ('9','September'),
            ('10','October'),
            ('11','November'),
            ('12','December')
            ], string="Month")
    day_from = fields.Integer('From')
    day_to = fields.Integer('To')
    number_of_alloc_day = fields.Float("Number Of Days")