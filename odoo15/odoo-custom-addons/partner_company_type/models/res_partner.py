# Copyright 2017-2018 ACSONE SA/NV
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models,api


class ResPartner(models.Model):
    _inherit = "res.partner"

    partner_company_type_id = fields.Many2one(
        comodel_name="res.partner.company.type", string="Legal Form"
    )
    
    is_vat_type=fields.Boolean(related="partner_company_type_id.is_vat_type",string='Is Vat Type')

    def name_get(self):
        result = []
        for rec in self:
            result.append((rec.id, '%s     -     %s     -     %s     ' % (rec.name,rec.mobile,rec.phone))) 	
        return result
    


    @api.onchange('partner_company_type_id')
    def onchange_partner_company_type_id(self):
        if self.partner_company_type_id:
            self.property_account_receivable_id = self.partner_company_type_id.account_recievable_id
            self.property_account_payable_id = self.partner_company_type_id.account_payable_id
        else:
            self.property_account_receivable_id = False
            self.property_account_payable_id = False
