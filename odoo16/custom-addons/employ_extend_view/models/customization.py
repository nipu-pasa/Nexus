from odoo import fields,models





class Employeecustomize(models.Model):

    _inherit="hr.employee"

    horoscope=fields.Char(String="Horoscope")

    bloodgroup=fields.Selection([('a+','A+'),('b+','B+'),('ab+','AB+'),('ab-','AB-')],string="Choose the bloodgroup")

    linkedin_profile=fields.Char(String="Linkedin Profile")

    facebook_profile=fields.Char(String="Facebook Profile")

    insta_profile=fields.Char(string="Instagram Profile")

    tt_profile=fields.Char(string="Tiktok Profile")

    # family=fields.Char(string="Family")


    name=fields.Char("Name")

    
