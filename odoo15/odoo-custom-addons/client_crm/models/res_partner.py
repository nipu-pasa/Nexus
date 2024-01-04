from odoo import models, fields,api
from odoo.exceptions import ValidationError


class Contacts(models.Model):
    _inherit = "res.partner"
    
    ward_no=fields.Integer(string='Ward Number')

    gender = fields.Selection([
        ('male', 'Male'), ('female', 'Female'), ('others', 'Others')], string='Gender')

    occupation_id = fields.Many2one(
        'occupation.occupation', string="Occupation")
    age_group = fields.Selection([
        ('18 t0 25', '18-25'),
        ('25 to 32', '25-32'),
        ('32 to 39', '32-39'),
        ('39 to 46', '39-46'),
        ('46 to 53', '46-53'),
        ('53 to 60', '53-60'),
        ('60 to 67', '60-67'),
        ('67 to 74', '67-74'),
        ('74 to 80', '74-80')],
        string='Age Group')

    def _default_country(self):
        return self.env['res.country'].search([('name', '=', 'Nepal')], limit=1).id

    country_id = fields.Many2one(
        'res.country',  index=True, ondelete='cascade', default=_default_country)
        
    @api.constrains('email')
    def _check_email(self):
        for rec in self:
            if rec.email:
                test = self.env['res.partner'].search([('email', '=', rec.email)])
                if len(test) > 1:
                    raise ValidationError("Email must be Unique")

    @api.constrains('mobile')
    def _check_mobile(self):
        for rec in self:
            if rec.mobile:
                test = self.env['res.partner'].search_count([('mobile', '=', rec.mobile)])
                if test > 1:
                    raise ValidationError("Mobile Number Must Be Unique")

    @api.constrains('vat')
    def _check_vat(self):
        for rec in self:
            if rec.vat:
                test = self.env['res.partner'].search_count([('vat', '=', rec.vat)])
                if test > 1:
                    raise ValidationError("Pan/Vat must be Unique")
class Occupation(models.Model):
    _name = 'occupation.occupation'
    _description = 'Occupation'
    _order = 'name'

    name = fields.Char(
        string='Occupation Name', required=True, help='The full name of the Occupation.')
