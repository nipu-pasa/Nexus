# Copyright 2017-2018 ACSONE SA/NV
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ResPartnerCompanyType(models.Model):

    _name = "res.partner.company.type"
    _description = "Partner Company Type"

    name = fields.Char(string="Title", required=True, translate=True)
    shortcut = fields.Char(string="Abbreviation", translate=True)
    is_vat_type=fields.Boolean(string='Is Vat Type')
    account_recievable_id=fields.Many2one('account.account',string="Account Receivable")
    account_payable_id=fields.Many2one('account.account',string="Account Payable")

    _sql_constraints = [
        ("name_uniq", "unique (name)", "Partner Company Type already exists!")
    ]
