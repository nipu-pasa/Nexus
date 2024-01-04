from odoo import fields, models, _


class HrJobInherit(models.Model):
    _inherit = 'hr.job'

    thres_amt = fields.Float('Threshold Amount', required=True, track_visibility="onchange")
    target_amt = fields.Float('Target Amount', required=True, track_visibility="onchange")
    stretch_amt = fields.Float('Stretch Amount', required=True, track_visibility="onchange")