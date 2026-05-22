from datetime import date

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError



class ResCompany(models.Model):
    _inherit = "res.company"
    
    
    def write(self, vals):
        domain = ['|', ('company_id','=', self.env.company.id), ('company_id','=', self.env.company.parent_id.id)]
        fy = self.env['account.fiscal.year'].sudo().search(domain, limit=1)
        if vals and not fy:
            raise ValidationError(_("Fiscal year of "+self.env.company.name+" company is not define."))
        return super(ResCompany, self).write(vals)
    
    
    
    
    
    
    
    

   