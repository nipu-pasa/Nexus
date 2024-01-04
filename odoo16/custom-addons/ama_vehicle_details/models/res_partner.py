from odoo import fields, models, _
from odoo import fields, models, _, api

    
class PartnerVechileDetails(models.Model):
    _name = 'vechile.details'
    _description = "Vechile Details"
    
    vechile_name = fields.Char(string="Vehicle Name")
    plate_no = fields.Char(string="Plate Number")
    make = fields.Char(string="Make")
    color = fields.Char(string="Color")
    partner_id = fields.Many2one('res.partner', 'Member')
    
class ResPartner(models.Model):
    _inherit = 'res.partner'
    
    vechile_ids = fields.Many2many('vechile.details', string="Vechile Details")
    


    # **************************************[Field That is Vice Versa With Parent And Child]**********************************
    @api.onchange('vechile_ids')
    def _onchange_household_staff_line(self):
        self.parent_id.update({
            'vechile_ids':[[6, 0, self.vechile_ids.ids]]
        })

        childs = self.env['res.partner'].browse(self.child_ids.ids)
        for ch in childs:
            ch.update({
                'vechile_ids':[[6, 0, self.vechile_ids.ids]]
            })

        child_multiple = self.env['res.partner'].browse(self.parent_id.child_ids.ids)
        for chm in child_multiple - self:
            chm.update({
                'vechile_ids':[[6, 0, self.vechile_ids.ids]]
            })


    # ******************************[CREATE METHOD]*****************************
    @api.model
    def create(self, vals_list):
        res =  super(ResPartner, self).create(vals_list)
        if res.parent_id:
            res.update({
                'vechile_ids':res.parent_id.vechile_ids,
            })
        return res

