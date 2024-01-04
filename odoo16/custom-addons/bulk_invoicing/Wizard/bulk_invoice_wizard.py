from odoo import fields, models, api, _
from odoo.exceptions import ValidationError


class BulkInvoicing(models.TransientModel):
    _name = 'bulk.invoice'
    _description = "Bulk Invoicing of Students"

    def action_create_invoice(self):
        invoices_created = 0

        for rec in self:
            if rec.partner_id:
                for student in rec.partner_id:
                    for line in rec.product_line_ids:
                        if line.quantity < 1:
                            raise ValidationError(
                                "Quantity must be greater than or equal to 1.")

                    invoice_lines = [(0, 0, {'product_id': line.product_id.id, 'discount': line.discount, 'tax_ids': line.tax_ids.ids,
                                      'quantity': line.quantity, 'price_unit': line.price_unit, 'account_id': line.account_id.id}) for line in rec.product_line_ids]
                    invoice = self.env['account.move'].sudo().create({
                        'partner_id': student.id,
                        'invoice_date': rec.invoice_date,
                        'journal_id': rec.journal_id.id,
                        'narration': rec.narration,
                        'currency_id': rec.currency_id.id,
                        'invoice_line_ids': invoice_lines,
                        'move_type': 'out_invoice',
                        'billing_period': rec.billing_period.id,
                        'course_id': student.course_id.id,
                        'lvl_id': student.level.id
                    })

                    # Call the action_invoice_create method to validate and create the invoice
                    invoice.action_post()
                    invoices_created += 1

        message = f"The invoices are created. Total invoices created: {invoices_created}"

        action = self.env.ref('account.action_move_out_invoice_type').id

        return (
            {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Success'),
                    'message': _(message),
                    'sticky': True,
                    'next': action,
                }
            }
        )

    product_line_ids = fields.One2many(
        'product.move.line', 'product_move_id',
        string='Product lines',
        readonly=False
    )

    invoice_date = fields.Date(
        string='Invoice/Bill Date',
        index=True,
        copy=False,
        default=fields.Date.today(),
    )
    partner_id = fields.Many2many(
        'res.partner',
        string='Students',
        ondelete='restrict',
        domain=[('is_company', '=', False)]
    )

    FILTER_OPTIONS = [
        ('course_id', 'Course'),
        ('level', 'Level'),
        ('intake', 'Intake'),
    ]

    filter_option = fields.Selection(FILTER_OPTIONS, string='Filter by')
    billing_period = fields.Many2one('billing.period', string="Billing Period")
    course_id = fields.Many2one('college.programme',  string="Course")
    level = fields.Many2one('student.level',  string="Level")
    intake = fields.Many2one('student.intake',  string="Intake")

    @api.onchange('course_id')
    def onchange_course_id(self):
        if self.course_id:
            students = self.env['res.partner'].search(
                [('class_name', '=', self.course_id.id)])
            self.partner_id = students
        else:
            self.partner_id = False

    @api.onchange('level')
    def onchange_level_id(self):
        if self.level:
            students = self.env['res.partner'].search(
                [('level', '=', self.level.id)])
            self.partner_id = students
        else:
            self.partner_id = False

    @api.onchange('intake')
    def onchange_intake(self):
        if self.intake:
            students = self.env['res.partner'].search(
                [('intake', '=', self.intake.id)])
            self.partner_id = students
        else:
            self.partner_id = False

    company_id = fields.Many2one(
        comodel_name='res.company',
        string='Company',
        compute='_compute_company_id', readonly=False,
        index=True,
    )

    @api.depends('journal_id')
    def _compute_company_id(self):
        for move in self:
            company_id = move.journal_id.company_id or self.env.company
            if company_id != move.company_id:
                move.company_id = company_id

    def _get_default_journal_id(self):
        return self.env['account.journal'].search([('name', '=', 'Customer Invoices')], limit=1)

    journal_id = fields.Many2one(
        'account.journal',
        string='Journal',
        default=_get_default_journal_id,
        required=True,
        check_company=True,
        # Add quotes around 'sale' to make it a string
        domain="[('type', '=', 'sale')]",
    )

    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        required=True,
        compute='_compute_currency_id',  readonly=False,
    )

    @api.depends('journal_id')
    def _compute_currency_id(self):
        for invoice in self:
            currency = (
                invoice.journal_id.currency_id
                or invoice.journal_id.company_id.currency_id
            )
            invoice.currency_id = currency

    # === Misc Information === #
    narration = fields.Html(
        string='Terms and Conditions',
        readonly=False,
    )


class ProductMoveLines(models.TransientModel):
    _name = 'product.move.line'
    _description = "Add Products for the invoices"

    product_move_id = fields.Many2one(
        'bulk.invoice', string='Move', inverse_name='product_line_ids')

    account_id = fields.Many2one(
        comodel_name='account.account',
        string='Account',
        compute='_compute_account_id',  readonly=False,
        domain="[('deprecated', '=', False), ('company_id', '=', company_id), ('is_off_balance', '=', False)]",

    )

    @api.depends('product_id')
    def _compute_account_id(self):
        for line in self:
            if line.product_id.property_account_income_id:
                line.account_id = line.product_id.property_account_income_id.id
            else:
                line.account_id=line.product_id.categ_id.property_account_income_categ_id.id
      
       

    name = fields.Char(
        string='Description',
        compute='_compute_name',
    )

    tax_ids = fields.Many2many(
        comodel_name='account.tax',
        string="Taxes",
        check_company=True,
        compute='_compute_tax_ids'
    )

    @api.depends('product_id')
    def _compute_tax_ids(self):
        for line in self:
            if line.product_id:
                line.tax_ids = line.product_id.taxes_id.filtered(
                    lambda tax: tax.company_id == line.product_move_id.company_id)
            else:
                line.tax_ids = False

    @api.depends('product_id')
    def _compute_name(self):
        for line in self:
            line.name = line.product_id.display_name

    product_id = fields.Many2one(
        comodel_name='product.product',
        string='Product',
        ondelete='restrict',
    )
    product_uom_id = fields.Many2one(
        comodel_name='uom.uom',
        string='Unit of Measure',
        compute='_compute_product_uom_id',
        domain="[('category_id', '=', product_uom_category_id)]",
        ondelete="restrict",
    )

    @api.depends('product_id')
    def _compute_product_uom_id(self):
        for line in self:
            line.product_uom_id = line.product_id.uom_id

    product_uom_category_id = fields.Many2one(
        comodel_name='uom.category',
        related='product_id.uom_id.category_id',
    )
    quantity = fields.Float(
        string='Quantity',
        digits='Product Unit of Measure',
        help="The optional quantity expressed by this line, eg: number of product sold. "
             "The quantity is not a legal requirement but is very useful for some reports.",
        default=1.0,
    )

    price_unit = fields.Float(
        string='Unit Price',
        # compute="_compute_price_unit",
        digits='Product Price',
        readonly=False
    )

    discount = fields.Float(
        string='Discount (%)',
        digits='Discount',
        default=0.0,
    )

    @api.onchange('product_id')
    def _onchange_product_id(self):
        if self.product_id:
            self.price_unit = self.product_id.lst_price
        else:
            self.price_unit = 0.0


class Account(models.Model):
    _inherit = "account.move"

    student_id = fields.Char(
        string="Student ID", related="partner_id.student_id")

    gender = fields.Selection(string="Gender", related="partner_id.gender")

    birthdate = fields.Date(string="Birthdate", related="partner_id.birthdate")

    londonmetid = fields.Char(string="LondonMet ID",
                              related="partner_id.londonmet_id")
    collegeid = fields.Char(string="College ID",
                            related="partner_id.college_id")
    admissiondate = fields.Date(
        string="Admission Date", related="partner_id.admission_date")

    classname = fields.Many2one(
        string="Course", related="partner_id.class_name")
    level = fields.Many2one(string="Level", related="partner_id.level")

    intake_id = fields.Many2one(string="Intake", related="partner_id.intake")
    billing_period = fields.Many2one('billing.period', string="Billing Period")


class Account(models.Model):
    _inherit = "account.move.line"

    student_id = fields.Char(
        string="Student ID", related="partner_id.student_id")

    gender = fields.Selection(string="Gender", related="partner_id.gender")

    birthdate = fields.Date(string="Birthdate", related="partner_id.birthdate")

    londonmetid = fields.Char(string="LondonMet ID",
                              related="partner_id.londonmet_id")
    collegeid = fields.Char(string="College ID",
                            related="partner_id.college_id")
    admissiondate = fields.Date(
        string="Admission Date", related="partner_id.admission_date")

    course = fields.Many2one(string="Course", related="partner_id.class_name")
    level = fields.Many2one(string="Level", related="partner_id.level")

    intake = fields.Many2one(string="Intake", related="partner_id.intake")
    billing_period = fields.Many2one(
        string="Billing Period", related="move_id.billing_period")
