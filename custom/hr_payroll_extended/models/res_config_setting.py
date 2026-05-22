from odoo import models, fields, _


class ResCompany(models.Model):
    _inherit = "res.company"

    probation_period = fields.Integer(
        string='Probation Period', default=6)
    enable_female_rebate = fields.Boolean(
        string='Female Rebate', default=False)
    maximum_deduction_threshold = fields.Float(
        string='SSF Deduction Threshold', default=500000.0)
    maximum_insurance_premium = fields.Float(
        string='Maximum Insurance Premium Threshold', default=40000.0)
    maximum_medical_insurance = fields.Float(
        string='Maximum Medical Insurance Threshold', default=20000.0)
    single_tax_slab = fields.Many2one('tax.slab', string='Single Tax Slab')
    couple_tax_slab = fields.Many2one('tax.slab', string='Couple Tax Slab')


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    enable_female_rebate = fields.Boolean(
        related='company_id.enable_female_rebate', readonly=False)
    probation_period = fields.Integer(
        related='company_id.probation_period', readonly=False)
    maximum_deduction_threshold = fields.Float(
        related='company_id.maximum_deduction_threshold', readonly=False)
    maximum_insurance_premium = fields.Float(
        related='company_id.maximum_insurance_premium', readonly=False)
    maximum_medical_insurance = fields.Float(
        related='company_id.maximum_medical_insurance', readonly=False)
    single_tax_slab = fields.Many2one(
        'tax.slab', related='company_id.single_tax_slab', readonly=False)
    couple_tax_slab = fields.Many2one(
        'tax.slab', related='company_id.couple_tax_slab', readonly=False)
