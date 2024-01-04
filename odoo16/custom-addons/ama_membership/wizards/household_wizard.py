# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class HouseHoldPetDetailsWizard(models.TransientModel):
    _name = "household.pet.details.wizard"

    name = fields.Char(string="Pet Name")
    vaccine_expiry_date = fields.Date(string="Vaccine Expiry Date")
    parent_id = fields.Many2one('res.partner', 'Member')

    def create_pet_details(self):
        new_pet = self.env['household.pet'].create({
            'name': self.name,
            'vaccine_expiry_date':self.vaccine_expiry_date,
            'parent_id':self.parent_id.id,
        })
        added_new_pet_lines = self.parent_id.household_pet_line + new_pet
        self.parent_id.household_pet_line = added_new_pet_lines
        childs = self.env['res.partner'].browse(self.parent_id.child_ids.ids)
        for ch in childs:
            ch.update({
                'household_pet_line':[[6, 0, added_new_pet_lines.ids]]
            })
        self.sync_pet_details(added_new_pet_lines)


    def sync_pet_details(self, pet_lines):
        parent_member = self.parent_id.parent_id
        if parent_member:
            parent_member.update({
                'household_pet_line':[[6, 0, pet_lines.ids]]
            })

            child_multiple = self.env['res.partner'].browse(parent_member.child_ids.ids)
            for chm in child_multiple - self.parent_id:
                chm.update({
                    'household_pet_line':[[6, 0, pet_lines.ids]]
                })


    class HouseHoldStaffDetailsWizard(models.TransientModel):
        _name = "household.staff.details.wizard"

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

        parent_id = fields.Many2one('res.partner', 'Member')

        def create_household_staff_details(self):
            new_staff = self.env['household.staff'].create({
                'name': self.name,
                'badge':self.badge,
                'position':self.position.id,
                'email': self.email,
                'phone':self.phone,
                'note':self.note,
                'fnsi': self.fnsi,
                'security_clearance_validity':self.security_clearance_validity,
                'id_expiry_date':self.id_expiry_date,
                'status': self.status,
                'parent_id':self.parent_id.id,
            })

            added_new_staff_lines = self.parent_id.household_staff_line + new_staff
            self.parent_id.household_staff_line = added_new_staff_lines
            childs = self.env['res.partner'].browse(self.parent_id.child_ids.ids)
            for ch in childs:
                ch.update({
                    'household_staff_line':[[6, 0, added_new_staff_lines.ids]]
                })
            self.sync_staff_details(added_new_staff_lines)


        def sync_staff_details(self, staff_lines):
            parent_member = self.parent_id.parent_id
            if parent_member:
                parent_member.update({
                    'household_staff_line':[[6, 0, staff_lines.ids]]
                })

                child_multiple = self.env['res.partner'].browse(parent_member.child_ids.ids)
                for chm in child_multiple - self.parent_id:
                    chm.update({
                        'household_staff_line':[[6, 0, staff_lines.ids]]
                    })