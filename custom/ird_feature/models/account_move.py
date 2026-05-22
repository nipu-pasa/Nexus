from odoo import models, fields, api
from num2words import num2words

class AccountMove(models.Model):
    _inherit = "account.move"

    pp_no = fields.Char(string="PP NO.")
    pp_date = fields.Date(string="PP Date")
    import_vat = fields.Float(string="Import VAT", store=True)
    symbol = fields.Char(string="Symbol", related='currency_id.symbol')
    partner_country_name = fields.Char(string="Partner Country", related="partner_id.country_id.name")


class AccountMoveLine(models.Model):
    _inherit = "account.move.line"

    prod_type = fields.Selection([('capital','Capital'),('trading','Trading')],string="Product Type",default='trading')
    tax_amount = fields.Float(string='Tax Amount', compute='_get_tax_amount', store=True)
    
    
    
    @api.depends('product_id', 'quantity', 'price_unit','tax_ids')
    def _get_tax_amount(self):
        for line in self:
            tax_ids = line.tax_ids
            vat_ids = tax_ids.filtered(lambda r: r.tax_group_id.name == 'Vat 13%')
            line.tax_amount = sum([(line.price_subtotal * vt.amount/100) for vt in vat_ids])