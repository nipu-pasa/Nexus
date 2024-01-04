# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class HouseHoldVehicleDetailsWizard(models.TransientModel):
    _name = "household.vehicle.details.wizard"

    vechile_name = fields.Char(string="Vehicle Name")
    plate_no = fields.Char(string="Plate Number")
    make = fields.Char(string="Make")
    color = fields.Char(string="Color")
    partner_id = fields.Many2one('res.partner', 'Member')

    def create_vehicle_details(self):
        new_vehicle = self.env['vechile.details'].create({
            'vechile_name': self.vechile_name,
            'plate_no':self.plate_no,
            'make': self.make,
            'color':self.color,
            'partner_id':self.partner_id.id,
        })
        added_new_vehicle_lines = self.partner_id.vechile_ids + new_vehicle
        self.partner_id.vechile_ids = added_new_vehicle_lines
        childs = self.env['res.partner'].browse(self.partner_id.child_ids.ids)
        for ch in childs:
            ch.update({
                'vechile_ids':[[6, 0, added_new_vehicle_lines.ids]]
            })
        self.sync_vehicle_details(added_new_vehicle_lines)


    def sync_vehicle_details(self, vehicle_lines):
        parent_member = self.partner_id.parent_id
        if parent_member:
            parent_member.update({
                'vechile_ids':[[6, 0, vehicle_lines.ids]]
            })

            child_multiple = self.env['res.partner'].browse(parent_member.child_ids.ids)
            for chm in child_multiple - self.partner_id:
                chm.update({
                    'vechile_ids':[[6, 0, vehicle_lines.ids]]
                })