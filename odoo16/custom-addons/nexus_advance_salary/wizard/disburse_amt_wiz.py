# -*- coding: utf-8 -*-
#################################################################################
# Author      : Acespritech Solutions Pvt. Ltd. (<www.acespritech.com>)
# Copyright(c): 2012-Present Acespritech Solutions Pvt. Ltd.
# All Rights Reserved.
#
# This program is copyright property of the author mentioned above.
# You can`t redistribute it and/or modify it.
#
#################################################################################

from odoo import fields, models, _
from datetime import date


class disburse_amt_wiz(models.TransientModel):
    _name = 'disburse.amt.wiz'

    cheque_no = fields.Char(string="Cheque Number", required=True, size=10)
    journal_id = fields.Many2one('account.journal', string="Journal", required=True)
    payable_acc_id = fields.Many2one('account.account',string="Payable")
    rec_acc_id = fields.Many2one('account.account',string="Receiveable")

    
    def disburse(self):
        adv_req_id = self.env['hr.advance.salary.request'].sudo().browse(self._context.get('active_id'))
        move_line = []
        move_line.append((0, 0, {'account_id': self.rec_acc_id.id,
                                 'name': '/',
                                 'debit': adv_req_id.approved_amt,
                                 'credit': 0
                                 }))
        move_line.append((0, 0, {'account_id': self.payable_acc_id.id,
                                 'name': '/',
                                 'debit': 0,
                                 'credit': adv_req_id.approved_amt
                                 }))
        move_id = self.env['account.move'].create({
                                                 'journal_id': self.journal_id.id,
                                                 'ref': adv_req_id.name,
                                                 'line_ids': move_line,
                                                 'cheque_ref': self.cheque_no
                                                  })
        move_id.post()
        
        adv_req_id.sudo().write({
                                 'state': 'paid', 
                                 'move_id': move_id.id, 
                                 'disburse_date':  date.today()
                                 })
        return True
        
    _sql_constraints = [('cheque_no_uniq', 'unique(cheque_no)',
                     'Cheque Number should be unique.')]

