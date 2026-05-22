from odoo import api, fields, models, _



class AccountJournal(models.Model):
    _inherit = 'account.journal'


    skip_sync = fields.Boolean(
        string=_("Skip Sync"),
        help=_("If checked, this journal will be skipped during synchronization processes."),
        default=False,
    )