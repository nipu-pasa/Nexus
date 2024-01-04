from odoo import fields, models, _, api
from validate_email import validate_email
import re
from odoo.exceptions import ValidationError
from datetime import datetime
from odoo.addons.phone_validation.tools import phone_validation


class ResPartner(models.Model):
    _inherit = 'res.partner'

    
    @api.model
    def _selection_dob_year(self):
        return [(str(n), str(n)) for n in range(1900, datetime.now().year+1)]
    
    @api.model
    def _selection_country_code(self):
        country = self.env['res.country'].search([],order='phone_code ASC').mapped('phone_code')
        sorted_code = sorted(set(country))
        return [(str(n), "+"+str(n)) for n in sorted_code]
    

    # ******************************[Inherited Fields]****************************************
    free_member = fields.Boolean(string='Member', help="Select if you want to give free membership.")
    member_number = fields.Char(string="Member Number")
    previous_member_number = fields.Char(string="Previous Member Number")
    emergency_name = fields.Char(string="Name",store=True, compute='_compute_emergency_name',inverse='_inverse_emergency_name')
    emergency_contact = fields.Char(string="Phone", store=True, compute='_compute_emergency_contact',inverse='_inverse_emergency_contact')
    emergency_email = fields.Char(string="Email", store=True, compute='_compute_emergency_email',inverse='_inverse_emergency_email')
    emergency_contact_address = fields.Char(string="Address", store=True, compute='_compute_emergency_address',inverse='_inverse_emergency_address')
    emergency_name_1 = fields.Char(string="Name",store=True, compute='_compute_emergency_name_1',inverse='_inverse_emergency_name_1')
    emergency_contact_1 = fields.Char(string="Phone", store=True, compute='_compute_emergency_contact_1',inverse='_inverse_emergency_contact_1')
    emergency_email_1 = fields.Char(string="Email", store=True, compute='_compute_emergency_email_1',inverse='_inverse_emergency_email_1')
    emergency_contact_address_1 = fields.Char(string="Address", store=True, compute='_compute_emergency_contact_address_1',inverse='_inverse_emergency_contact_address_1')
    rfid_number = fields.Char(string="RFID Number")
    personal_id_no = fields.Char(string="ID")
    year_born = fields.Selection('_selection_dob_year', string="Year Born")
    member_nationality = fields.Many2one('res.country',string="Nationality")
    nationality = fields.Many2one('country.nationality',string="Nationality")
    start_date = fields.Date(string="Start Date")
    closing_date = fields.Date(string="Closing Date")
    id_expiry_date = fields.Date(string="ID Expiry Date")
    visa_expiry_date = fields.Date(string="Visa Expiry Date")
    visa_type = fields.Many2one('res.partner.visa.type', string="Visa Type")
    partner_relative_ids = fields.One2many("res.partner.family", "related_partner_id", string="Family Details")
    passport_type = fields.Many2one("res.partner.passport.type", string="Passport Type")
    country_of_pass_issuance = fields.Many2one("res.country", string="Passport Issued Country")
    member_type = fields.Selection([('customer','Customer'),('vendor','Vendor')], default='customer', string="Member Type")
    code_of_conduct = fields.Boolean(string="Code of Conduct")
    general_liability =fields.Boolean(string="General Liability")
    guest_policy = fields.Boolean(string="Guest Policy")
    swimming_policy = fields.Boolean(string="Swimming Policy")
    pet_favour_and_liability = fields.Boolean(string="Pet Waiver & Liability")
    locker_form = fields.Boolean(string="Locker Form")
    amount_deposit = fields.Float(string="Deposit Amount", readonly=True)
    member_note = fields.Text(string="Note")
    household_staff_line = fields.Many2many('household.staff', string='Household Staff')
    household_pet_line = fields.Many2many('household.pet', string='HOUSEHOLD PET DETAILS')
    is_parent_existed = fields.Boolean(string="Parent", compute="_get_is_parent_existed")
    phone_1_zip = fields.Many2one('country.calling.code',string="Country Code")
    phone_2_zip = fields.Many2one('country.calling.code',string="Country Code")
    ama_card_id_no = fields.Char(string="AMA Card ID")
    ama_id_exp_date = fields.Date(string="AMA ID Expiry date")
    # subscription_stage = fields.Char(string="Subscription Status", compute="_get_subscription_stage")

# **************************************[Field That is Vice Versa With Parent And Child]**********************************
    @api.onchange('household_staff_line')
    def _onchange_household_staff(self):
        self.parent_id.update({
            'household_staff_line':[[6, 0, self.household_staff_line.ids]]
        })

        childs = self.env['res.partner'].browse(self.child_ids.ids)
        for ch in childs:
            ch.update({
                'household_staff_line':[[6, 0, self.household_staff_line.ids]]
            })

        child_multiple = self.env['res.partner'].browse(self.parent_id.child_ids.ids)
        for chm in child_multiple - self:
            chm.update({
                'household_staff_line':[[6, 0, self.household_staff_line.ids]]
            })

    @api.onchange('household_pet_line')
    def _onchange_household_pet_line(self):
        self.parent_id.update({
            'household_pet_line':[[6, 0, self.household_pet_line.ids]]
        })

        childs = self.env['res.partner'].browse(self.child_ids.ids)
        for ch in childs:
            ch.update({
                'household_pet_line':[[6, 0, self.household_pet_line.ids]]
            })

        child_multiple = self.env['res.partner'].browse(self.parent_id.child_ids.ids)
        for chm in child_multiple - self:
            chm.update({
                'household_pet_line':[[6, 0, self.household_pet_line.ids]]
            })

    @api.depends('emergency_name')
    def _compute_emergency_name(self):
        for rec in self:
            if rec.parent_id:
                rec.parent_id.emergency_name = rec.emergency_name

            if rec.child_ids:
                for ch in rec.child_ids:
                    ch.emergency_name = rec.emergency_name

    @api.depends('emergency_name')
    def _inverse_emergency_name(self):
        for rec in self:
            for rec in self:
                if rec.parent_id:
                    rec.parent_id.emergency_name = rec.emergency_name

                if rec.child_ids:
                    for ch in rec.child_ids:
                        ch.emergency_name = rec.emergency_name

    @api.depends('emergency_contact')
    def _compute_emergency_contact(self):
        for rec in self:
            if rec.parent_id:
                rec.parent_id.emergency_contact = rec.emergency_contact

            if rec.child_ids:
                for ch in rec.child_ids:
                    ch.emergency_contact = rec.emergency_contact

    @api.depends('emergency_contact')
    def _inverse_emergency_contact(self):
        for rec in self:
            for rec in self:
                if rec.parent_id:
                    rec.parent_id.emergency_contact = rec.emergency_contact

                if rec.child_ids:
                    for ch in rec.child_ids:
                        ch.emergency_contact = rec.emergency_contact

    @api.depends('emergency_email')
    def _compute_emergency_email(self):
        for rec in self:
            if rec.parent_id:
                rec.parent_id.emergency_email = rec.emergency_email

            if rec.child_ids:
                for ch in rec.child_ids:
                    ch.emergency_email = rec.emergency_email

    @api.depends('emergency_email')
    def _inverse_emergency_email(self):
        for rec in self:
            for rec in self:
                if rec.parent_id:
                    rec.parent_id.emergency_email = rec.emergency_email

                if rec.child_ids:
                    for ch in rec.child_ids:
                        ch.emergency_email = rec.emergency_email

    @api.depends('emergency_contact_address')
    def _compute_emergency_address(self):
        for rec in self:
            if rec.parent_id:
                rec.parent_id.emergency_contact_address = rec.emergency_contact_address

            if rec.child_ids:
                for ch in rec.child_ids:
                    ch.emergency_contact_address = rec.emergency_contact_address

    @api.depends('emergency_contact_address')
    def _inverse_emergency_address(self):
        for rec in self:
            for rec in self:
                if rec.parent_id:
                    rec.parent_id.emergency_contact_address = rec.emergency_contact_address

                if rec.child_ids:
                    for ch in rec.child_ids:
                        ch.emergency_contact_address = rec.emergency_contact_address

    @api.depends('emergency_name_1')
    def _compute_emergency_name_1(self):
        for rec in self:
            if rec.parent_id:
                rec.parent_id.emergency_name_1 = rec.emergency_name_1

            if rec.child_ids:
                for ch in rec.child_ids:
                    ch.emergency_name_1 = rec.emergency_name_1

    @api.depends('emergency_name_1')
    def _inverse_emergency_name_1(self):
        for rec in self:
            for rec in self:
                if rec.parent_id:
                    rec.parent_id.emergency_name_1 = rec.emergency_name_1

                if rec.child_ids:
                    for ch in rec.child_ids:
                        ch.emergency_name_1 = rec.emergency_name_1

    @api.depends('emergency_contact_1')
    def _compute_emergency_contact_1(self):
        for rec in self:
            if rec.parent_id:
                rec.parent_id.emergency_contact_1 = rec.emergency_contact_1

            if rec.child_ids:
                for ch in rec.child_ids:
                    ch.emergency_contact_1 = rec.emergency_contact_1

    @api.depends('emergency_contact_1')
    def _inverse_emergency_contact_1(self):
        for rec in self:
            for rec in self:
                if rec.parent_id:
                    rec.parent_id.emergency_contact_1 = rec.emergency_contact_1

                if rec.child_ids:
                    for ch in rec.child_ids:
                        ch.emergency_contact_1 = rec.emergency_contact_1

    @api.depends('emergency_email_1')
    def _compute_emergency_email_1(self):
        for rec in self:
            if rec.parent_id:
                rec.parent_id.emergency_email_1 = rec.emergency_email_1

            if rec.child_ids:
                for ch in rec.child_ids:
                    ch.emergency_email_1 = rec.emergency_email_1

    @api.depends('emergency_email_1')
    def _inverse_emergency_email_1(self):
        for rec in self:
            for rec in self:
                if rec.parent_id:
                    rec.parent_id.emergency_email_1 = rec.emergency_email_1

                if rec.child_ids:
                    for ch in rec.child_ids:
                        ch.emergency_email_1 = rec.emergency_email_1

    @api.depends('emergency_contact_address_1')
    def _compute_emergency_contact_address_1(self):
        for rec in self:
            if rec.parent_id:
                rec.parent_id.emergency_contact_address_1 = rec.emergency_contact_address_1

            if rec.child_ids:
                for ch in rec.child_ids:
                    ch.emergency_contact_address_1 = rec.emergency_contact_address_1

    @api.depends('emergency_contact_address_1')
    def _inverse_emergency_contact_address_1(self):
        for rec in self:
            for rec in self:
                if rec.parent_id:
                    rec.parent_id.emergency_contact_address_1 = rec.emergency_contact_address_1

                if rec.child_ids:
                    for ch in rec.child_ids:
                        ch.emergency_contact_address_1 = rec.emergency_contact_address_1

    
    # @api.depends('household_pet_line')
    # def _compute_household_pet_line(self):
    #     for rec in self:
    #         if rec.parent_id:
    #             rec.parent_id.household_pet_line = rec.household_pet_line

    #         if rec.child_ids:
    #             for ch in rec.child_ids:
    #                 ch.household_pet_line = rec.household_pet_line

    # @api.depends('household_pet_line')
    # def _inverse_household_pet_line(self):
    #     for rec in self:
    #         for rec in self:
    #             if rec.parent_id:
    #                 rec.parent_id.household_pet_line = rec.household_pet_line

    #             if rec.child_ids:
    #                 for ch in rec.child_ids:
    #                     ch.household_pet_line = rec.household_pet_line

# **************************************[END]**********************************

    @api.onchange('phone', 'country_id', 'company_id')
    def _onchange_phone_validation(self):
        if self.phone and self.phone.find('+') == -1:
            self.phone = '+'+str(self.phone_1_zip.phone_code)+' '+self.phone

    @api.onchange('mobile', 'country_id', 'company_id')
    def _onchange_mobile_validation(self):
        if self.mobile and self.mobile.find('+') == -1:
            self.mobile = '+'+str(self.phone_2_zip.phone_code)+' '+self.mobile

    @api.onchange('phone_1_zip')
    def _onchange_phone_1_zip_validation(self):
        if self.phone:
            self.phone = False

    @api.onchange('phone_2_zip')
    def _onchange_phone_2_zip_validation(self):
        if self.mobile:
            self.mobile = False

    # @api.depends('sale_order_ids.stage_id')
    # def _get_active_member(self):
    #     for rec in self:
    #         in_progress = self.env['sale.order.stage'].search([('category','=','progress')],limit=1)
    #         domain = [
    #             ('partner_id','=',rec.id),
    #             ('is_subscription','=',True),
    #             ('stage_id','=',in_progress.id)
    #         ]
    #         active = self.env['sale.order'].search_count(domain)
    #         if active > 0:
    #             rec.active_member = True
    #             if rec.child_ids and rec.membership_type_id.member_count != 'one':
    #                 for child in rec.child_ids:
    #                     child.active_member = True
    #         else:
    #             rec.active_member = False
    #             if rec.child_ids:
    #                 for child in rec.child_ids:
    #                     child.active_member = False
    
    # def _get_subscription_stage(self):
    #     for rec in self:
    #         domain = []
    #         if rec.parent_id:
    #             domain = [
    #                 ('partner_id','=',rec.parent_id.id),
    #                 ('is_subscription','=',True)
    #             ]
    #         else:
    #             domain = [
    #                 ('partner_id','=',rec.id),
    #                 ('is_subscription','=',True)
    #             ]
    #         subscription_id = self.env['sale.order'].search(domain, order='id DESC',limit=1)
    #         if rec.active_member:
    #             rec.subscription_stage =  subscription_id.stage_id.name
    #         else:
    #             rec.subscription_stage =  False


            # and rec.membership_type_id.member_count != 'one'

    @api.depends('parent_id')
    def _get_is_parent_existed(self):
        for rec in self:
            if rec.parent_id:
                rec.is_parent_existed = True
            else:
                rec.is_parent_existed = False

    @api.constrains('mobile')
    def validate_mobile(self):
        """Get all numbers and add check the length"""
        # if not self.mobile:
        #     raise ValidationError(_("Please use a valid mobile number."))
        # else:
        for rec in self:
            if rec.mobile:
                numbers = re.sub('\D','',rec.mobile)
                is_mobile_valid = True if len(numbers)==13 and any(mn.isalpha() for mn in rec.mobile) else False
                if not len(numbers)==13 and any(mn.isalpha() for mn in rec.mobile):
                    raise ValidationError(_("Please use 10 digit Valid mobile number."))
                
    # ******************************[CREATE METHOD]*****************************
    @api.model
    def create(self, vals_list):
        res =  super(ResPartner, self).create(vals_list)
        if res.parent_id:
            res.update({
                'emergency_name' : res.parent_id.emergency_name,
                'emergency_contact' : res.parent_id.emergency_contact,
                'emergency_email' : res.parent_id.emergency_email,
                'emergency_contact_address' : res.parent_id.emergency_contact_address,
                'household_pet_line':res.parent_id.household_pet_line,
                'household_staff_line':res.parent_id.household_staff_line,
            })

        return res

class HouseholdStaff(models.Model):
    _name = 'household.staff'
    _inherit = ['format.address.mixin', 'avatar.mixin']

    name = fields.Char(string="Name")
    badge = fields.Char(string="AMA ID Badge #")
    position = fields.Many2one("household.staff.position", string="Position")
    email = fields.Char(string="Email")
    phone = fields.Char(string="Phone")
    note = fields.Text(string="Notes")
    fnsi = fields.Char(string="Submitted to FNSI on")
    security_clearance_validity = fields.Date(string="Security Clearance Validity")
    id_expiry_date = fields.Date(string="ID Expiration")
    status = fields.Selection([('active', 'Active'),('open', 'Open'),('rejected', 'Rejected'),
                               ('transferred', 'Transferred'),('notactive', 'Not Active'),
                               ('apprbna', 'Approved But Not Active'),
                               ('pendingrso', 'Pending RSO'),('banned', 'Banned'),
                               ],'Status', default=False)

    parent_id = fields.Many2one('res.partner', 'Partners')

    # Extra Field That dont need
    members_name = fields.Char(string="Member's Name")
    account_number = fields.Char(string="Account Number", related='parent_id.member_number')
    first_name = fields.Char(string="First Name")
    last_name = fields.Char(string="Last Name")
    full_name = fields.Char(string="Full Name")

class HouseholdPet(models.Model):
    _name = 'household.pet'

    name = fields.Char(string="Pet Name")
    vaccine_expiry_date = fields.Date(string="Vaccine Expiry Date")

    parent_id = fields.Many2one('res.partner', 'Member')
    
class VehicleColor(models.Model):
    _name = 'vehicle.color'

    name = fields.Char(string="Color Name")