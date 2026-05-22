from odoo import fields, models, tools

class DeliveryManagement(models.Model):
    _name="dealer.management"
    # _rec_name ="name"

    name = fields.Char(string="Name")
    notebook_ids = fields.One2many('dealer.management.line', 'notebook_id', string="Notebook")


class DeliveryManagementLine(models.Model):
    _name="dealer.management.line"

    notebook_id = fields.Many2one('dealer.management', string="Notebook Id")
    categ_id = fields.Many2one('product.category', 'Product Category',
                                 required=True)
    
    yearly_discount = fields.Float(string="Yearly Discount")