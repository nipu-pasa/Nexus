# -*- coding: utf-8 -*-

from odoo import api, fields, models, _


class HouseholdStaffPosition(models.Model):
	_name = 'household.staff.position'
	

	name = fields.Char(string="Name")
	
    