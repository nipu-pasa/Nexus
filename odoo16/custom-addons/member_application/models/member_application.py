# -*- coding: utf-8 -*-

from odoo import api, fields, models, _
import odoo.addons.decimal_precision as dp
from odoo.exceptions import UserError, ValidationError
from datetime import datetime

class MemberApplication(models.Model):
	_name = 'member.application'
	_inherit = ['mail.thread', 'mail.activity.mixin','format.address.mixin', 'avatar.mixin']
	_description = 'Member Application'
	_order = 'id desc'

	name = fields.Char(index=True, default_export_compatible=True)

	# address fields
	street = fields.Char()
	street2 = fields.Char()
	zip = fields.Char(change_default=True)
	city = fields.Char()
	state_id = fields.Many2one("res.country.state", string='State', ondelete='restrict', domain="[('country_id', '=?', country_id)]")
	country_id = fields.Many2one('res.country', string='Country', ondelete='restrict')
	country_code = fields.Char(related='country_id.code', string="Country Code")

	email = fields.Char()
	phone1 = fields.Char(unaccent=False)
	phone2 = fields.Char(unaccent=False)
	active = fields.Boolean(default=True)
	color = fields.Integer(string='Color Index', default=0)

	@api.model
	def _get_default_company(self):
		company_id = self.env['res.company']._company_default_get(self._name)
		return self.env['res.company'].browse(company_id.id)

	company_id = fields.Many2one('res.company', 'Company', required=True,
								 default=_get_default_company,
								 track_visibility='onchange')
	
	state = fields.Selection(selection=[('open', 'Open'),
										('approved', 'Approved'),
										('reject', 'Rejected'),
										('hold', 'Hold')], string='Status', track_visibility='onchange',index=True,default='open')
		
	def _default_category(self):
		return self.env['res.partner.category'].browse(self._context.get('category_id'))
	
	category_id = fields.Many2many('res.partner.category', string="Tags")
	note = fields.Text('Note')

	# Membership Details

	@api.model
	def _selection_dob_year(self):
		return [(str(n), str(n)) for n in range(1900, datetime.now().year+1)]

	member_number = fields.Char(string="Member Number")

	emergency_name = fields.Char(string="Name")
	emergency_contact = fields.Char(string="Phone")
	emergency_email = fields.Char(string="Email")
	emergency_contact_address = fields.Char(string="Address")

	emergency_name_1 = fields.Char(string="Name")
	emergency_contact_1 = fields.Char(string="Phone")
	emergency_email_1 = fields.Char(string="Email")
	emergency_contact_address_1 = fields.Char(string="Address")

	rfid_number = fields.Char(string="RFID Number")
	personal_id_no = fields.Char(string="ID")
	year_born = fields.Selection('_selection_dob_year', string="Year Born")

	member_nationality = fields.Many2one('res.country',string="Nationality")
	start_date = fields.Date(string="Start Date")
	closing_date = fields.Date(string="Closing Date")
	id_expiry_date = fields.Date(string="ID Expiry Date")
	passport_type = fields.Many2one("res.partner.passport.type", string="Passport Type")
	country_of_pass_issuance = fields.Many2one("res.country", string="Passport Issued Country")

	member_type = fields.Selection([('customer','Customer'),('vendor','Vendor')], default='customer', string="Member Type")
	code_of_conduct = fields.Boolean(string="Code of Conduct")
	general_liability =fields.Boolean(string="General Liability")
	guest_policy = fields.Boolean(string="Guest Policy")
	swimming_policy = fields.Boolean(string="Swimming Policy")
	pet_favour_and_liability = fields.Boolean(string="Pet Favour & Liability")
	locker_form = fields.Boolean(string="Locker Form")
	member_note = fields.Text(string="Note")
	household_staff_line = fields.One2many('household.staff.line', 'parent_id', string='Household Staff')
	relation_id = fields.Many2one("res.partner.relation", string="Relation")
	parent_id = fields.Many2one('member.application', string='Parent', index=True)
	member = fields.Many2one('res.partner', string='Member', ondelete='restrict')
	is_member_available =fields.Boolean(string="Is Member Available",compute='_get_member_avail')
	child_ids = fields.One2many('member.application', 'parent_id', string='Contact', domain=[('active', '=', True)])  # force "active_test" domain to bypass _search() override

	@api.depends('member')
	def _get_member_avail(self):
		for rec in self:
			if rec.member:
				rec.is_member_available = True
			else:
				rec.is_member_available = False

	def approve_application(self):
		for rec in self:
			rec.state = 'approved'

	def reject_application(self):
		for rec in self:
			rec.state = 'reject'

	def hold_application(self):
		for rec in self:
			rec.state = 'hold'
	
	def open_application(self):
		for rec in self:
			rec.state = 'open'


	def create_member(self):
		member_ids = self.env['res.partner'].search_count([('member_application','=',self.id)])
		if member_ids > 0:
			raise ValidationError(_("This Member has already been created."))
		
		member = self.env['res.partner']
		new_member = member.create({
			'name':self.name,
			'image_1920':self.image_1920,
			'street':self.street,
			'street2':self.street2,
			'city':self.city,
			'zip':self.zip,
			'country_id':self.country_id.id,
			'phone':self.phone1,
			'mobile':self.phone2,
			'email':self.email,
			'category_id':self.category_id,
			'member_number':self.member_number,
			'start_date':self.start_date,
			'closing_date':self.closing_date,
			'member_type':self.member_type,
			'personal_id_no':self.personal_id_no,
			'member_nationality':self.member_nationality.id,
			'year_born':self.year_born,
			'id_expiry_date':self.id_expiry_date,
			'rfid_number':self.rfid_number,
			'passport_type':self.passport_type,
			'country_of_pass_issuance':self.country_of_pass_issuance.id,
			'guest_policy':self.guest_policy,
			'code_of_conduct':self.code_of_conduct,
			'general_liability':self.general_liability,
			'swimming_policy':self.swimming_policy,
			'pet_favour_and_liability':self.pet_favour_and_liability,
			'locker_form':self.locker_form,
			'emergency_name':self.emergency_name,
			'emergency_contact':self.emergency_contact,
			'emergency_email':self.emergency_email,
			'emergency_contact_address':self.emergency_contact_address,
			'emergency_name_1':self.emergency_name_1,
			'emergency_contact_1':self.emergency_contact_1,
			'emergency_email_1':self.emergency_email_1,
			'emergency_contact_address_1':self.emergency_contact_address_1,
			'member_note':self.member_note,
			'membership_state':'free',
			'free_member':True,
			'member_application':self.id,
		})

		if new_member:
			self.member = new_member.id

		if new_member and self.household_staff_line:
			household = self.env['household.staff']
			for line in self.household_staff_line:
				household.create({
					'name':line.name,
					'badge':line.badge,
					'position':line.position,
					'email':line.email,
					'phone':line.phone,
					'note':line.note,
					'fnsi':line.fnsi,
					'security_clearance_validity':line.security_clearance_validity,
					'id_expiry_date':line.id_expiry_date,
					'status':line.status,
					'parent_id':new_member.id
				})

		if new_member and self.child_ids:
			child = self.env['res.partner']
			for line in self.child_ids:
				child.create({
					'name':line.name,
					'relation_id':line.relation_id.id,
					'image_1920':line.image_1920,
					'member_nationality':line.member_nationality.id,
					'year_born':line.year_born,
					'id_expiry_date':line.id_expiry_date,
					'rfid_number':line.rfid_number,
					'passport_type':line.passport_type,
					'country_of_pass_issuance':line.country_of_pass_issuance.id,
					'email':line.email,
					'phone':line.phone1,
					'mobile':line.phone2,
					'type':'contact',
					'free_member':True,
					'membership_state':'free',
					'parent_id':new_member.id
				})


		# if new_member:
		# 	title = _("Member has been created Successfully!")
		# 	message = _("Member has been created Successfully!")
		# 	action = self.env.ref('membership.action_membership_members')
		# 	return {
		# 	'type': 'ir.actions.client',
		# 	'tag': 'display_notification',
		# 		'params': {
		# 			'title': title,
		# 			'message': message,
		# 			# 'links':[{
		# 			# 	'label':new_member.name,
		# 			# 	'url':f'#action={action.id}&id={new_member.id}&model=res.partner&view_type=form',
		# 			# }],
		# 			'sticky': False,
		# 		}
		# 	}
			




class HouseholdStaffLine(models.Model):
        _name = 'household.staff.line'

        name = fields.Char(string="Name")
        badge = fields.Char(string="AMA ID Badge #")
        position = fields.Many2one("household.staff.position", string="Position")
        email = fields.Char(string="Email")
        phone = fields.Char(string="Phone")
        note = fields.Char(string="Notes")
        fnsi = fields.Char(string="Submitted to FNSI on")
        security_clearance_validity = fields.Date(string="Security Clearance Validity")
        id_expiry_date = fields.Date(string="ID Expiration")
        status = fields.Selection([ ('not_active', 'Not active'),('active', 'Active'),('trans', 'Transferred')],'Status', default=False)

        parent_id = fields.Many2one('member.application', 'Members')
