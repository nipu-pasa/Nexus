from odoo import fields, models, _, api

class MemberRelation(models.Model):
    _name = 'res.partner.family'
    _description = "Relatives to the member"

    name=fields.Char(string="Name")
    relation = fields.Many2one('res.partner.relation',string="Relation")
    contact_no = fields.Char(string="Contact")
    email = fields.Char(string="Email")
    related_partner_id = fields.Many2one(comodel_name='res.partner',string="Related Partner")

class PartnerRelation(models.Model):
    _name = 'res.partner.relation'

    name = fields.Char(string="Relation")

class PartnerPassport(models.Model):
    _name = 'res.partner.passport.type'

    name = fields.Char(string="Passport Type")

class PartnerVisa(models.Model):
    _name = 'res.partner.visa.type'

    name = fields.Char(string="Passport Type")