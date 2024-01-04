from odoo import fields, models, _, api

class ContactsInherited(models.Model):
    _inherit="res.partner"
    
    def name_get(self):
        result = []
        for rec in self:
            if rec.member_number:
                result.append((rec.id, '%s-%s' % (rec.name, rec.member_number)))
            else:
                result.append((rec.id, rec.name))
        return result

        
