from odoo import models, fields, api

class AccountMove(models.Model):
    _inherit = "account.move"

    total_qty = fields.Float(string="Total Quantity", compute='_compute_total_details', store=True)
    total_sub_total = fields.Monetary(
        string='Subtotal',
        compute='_compute_total_details', 
        store=True,
        currency_field='currency_id',
    )
    total_trade_discount = fields.Monetary(
        string='Total Trade Discount',
        compute='_compute_total_details', 
        store=True,
        currency_field='currency_id',
    )

    @api.depends('invoice_line_ids.quantity', 'invoice_line_ids.clean_price', 'invoice_line_ids.trade_discount')
    def _compute_total_details(self):
        """Optimized computation of invoice totals using SQL for better performance"""
        for invoice in self:
            # Use mapped with lambda for single database query per field
            invoice.total_qty = sum(invoice.invoice_line_ids.mapped('quantity'))
            invoice.total_sub_total = sum(invoice.invoice_line_ids.mapped('clean_price'))
            invoice.total_trade_discount = sum(invoice.invoice_line_ids.mapped('trade_discount'))


class AccountMoveLine(models.Model):
    _inherit = "account.move.line"

    clean_price = fields.Monetary(
        string='Clean Price',
        compute='_compute_clean_price',
        store=True,  
        currency_field='currency_id',
    )
    trade_discount = fields.Monetary(
        string='Trade Discount',
        currency_field='currency_id',
        compute='_compute_clean_price',
        store=True,  
    )

    @api.depends('quantity', 'price_unit', 'discount')
    def _compute_clean_price(self):
        """Optimized computation of line prices and discounts"""
        for line in self:
            line.clean_price = line.quantity * line.price_unit
            line.trade_discount = (line.clean_price * (line.discount or 0.0)) / 100.0