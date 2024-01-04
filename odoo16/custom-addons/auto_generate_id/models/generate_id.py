from odoo import models,fields,api

import logging
_logger = logging.getLogger(__name__)





class GenerateId(models.Model):
    _inherit='hr.employee'



    identification_number=fields.Integer(string="Card ID",compute="generate",store=True,readonly=True,tracking=True)
    @api.depends('joining_date')
    def generate(self):
        for record in self:
            if record.joining_date:
                employees_with_joining_date = self.env['hr.employee'].search(
                    [('active', '=', True),('joining_date', '!=', False)], order="joining_date ASC")
                index = list(employees_with_joining_date).index(record) + 1
                record.identification_number = index
            else:
                record.identification_number = 0

    @api.model
    def create(self, vals):
            identification_number = self.env['ir.sequence'].next_by_code('my_sequence_code')
            vals['identification_number'] = identification_number
            res = super(GenerateId, self).create(vals)
            res.write({'identification_number': identification_number})
            return res




    


    


       