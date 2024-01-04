# -*- coding: utf-8 -*-

import time
from odoo import api, models, _
from datetime import date, datetime
from datetime import timedelta
from odoo.exceptions import UserError
from operator import itemgetter


class ReportLedgerConfirmLetter(models.AbstractModel):
    _name = 'report.partner_detail_report.partner_detail_template'
    _description = 'Partner Details Report'

    def _get_opening_balance(self, docs):
        cr1 = self.env.cr
        cr1.execute("""select COALESCE(sum(l.debit - l.credit),0) as opening_bal
                    from account_move_line l
                    join account_move m on l.move_id = m.id
                    join account_account a on l.account_id = a.id
                    where a.account_type in ('asset_receivable','liability_payable') and m.state = 'posted' and
                    l.company_id = %s and l.partner_id = %s and l.date < %s""", (self.env.company.id, docs.partner_id.id, docs.date_from))
        result11 = cr1.dictfetchone()
        opening_balance = result11['opening_bal']
        return opening_balance


    def _get_invoices(self, docs):
        res = []
        partner_move_lines = self.get_partner_acc_moves(docs.partner_id, docs.date_from, docs.date_to)
        journal_ids = [inv.get('journal_id') for inv in partner_move_lines]
        sorted_jrnl_ids = [*set(journal_ids)]
        journals = self.env['account.journal'].browse(sorted_jrnl_ids)
        for final_invoice in partner_move_lines:
            aml_id = self.env['account.move.line'].browse(
                int(final_invoice.get('id')))
            amout_total = (
                final_invoice['debit'] - final_invoice['credit'])
            amount_due = self._get_due_amount(
                final_invoice, amout_total, aml_id)

            acc_move = self.env['account.move'].browse(
                final_invoice['move_id'])
            pos_order = self.env['pos.order'].search(
                [('session_move_id', '=', acc_move.id)])
            if amout_total > 0.0:
                res.append({
                    'inv_id': final_invoice['move_id'],
                    'inv_name': final_invoice['move_name'],
                    'inv_date': final_invoice['invoice_date'],
                    'inv_total': amout_total,
                    'inv_payment': 0.0 - (amout_total - amount_due),
                    'balance': amount_due,
                    'journal_id': final_invoice['journal_id'],
                    'inv_items': acc_move.invoice_line_ids if final_invoice['move_type'] == 'out_invoice' else pos_order.lines if pos_order else False,
                    'is_product':True
                })
            else:
                if not aml_id.matched_credit_ids and not aml_id.matched_debit_ids:
                    res.append({
                        'inv_id': final_invoice['move_id'],
                        'inv_name': final_invoice['move_name'],
                        'inv_date': final_invoice['invoice_date'],
                        'inv_total': 0.0,
                        'inv_payment': 0.0 - final_invoice['credit'],
                        'balance': 0.0 - final_invoice['credit'],
                        'journal_id': final_invoice['journal_id'],
                        'inv_items': aml_id.name,
                        'is_product':False
                    })
        return res

    def _get_due_amount(self, final_invoice, amout_total, aml_id):
        if final_invoice['move_type'] == 'out_invoice':
            return final_invoice['amount_residual'] if final_invoice['amount_residual'] != None else amout_total
        elif aml_id.matched_credit_ids:
            return amout_total - sum([i.amount for i in aml_id.matched_credit_ids])
        elif aml_id.matched_debit_ids:
            return amout_total + sum([i.amount for i in aml_id.matched_debit_ids])
        else:
            return amout_total

    def get_partner_acc_moves(self, partner,date_from,date_to):
        params = [partner.id, tuple(['posted']),date_from,date_to]
        query = """
            SELECT m.id as move_id, p.name,"account_move_line".date as invoice_date, m.name as move_name,"account_move_line".date_maturity as due_date,
                "account_move_line".debit,"account_move_line".credit,m.amount_residual, m.id as invoice_id, "account_move_line".id as id, m.move_type,aj.id as journal_id
            FROM account_move_line
            LEFT JOIN res_partner p ON ("account_move_line".partner_id = p.id)
            LEFT JOIN account_move m ON (m.id="account_move_line".move_id)
            JOIN account_account acc ON ("account_move_line".account_id = acc.id)
            JOIN account_journal aj ON ("account_move_line".journal_id = aj.id)
            WHERE "account_move_line".partner_id = %s
                AND m.state IN %s
                AND acc.account_type IN ('asset_receivable')
                AND "account_move_line".date BETWEEN %s AND %s
                ORDER BY "account_move_line".date ASC"""
        self.env.cr.execute(query, tuple(params))
        res = self.env.cr.dictfetchall()
        return res

    def _get_partner_details(self, docs):
        jrl_lst = []
        invoices = self._get_invoices(docs)
        journal_ids = [inv.get('journal_id') for inv in invoices]
        sorted_jrnl_ids = [*set(journal_ids)]
        journals = self.env['account.journal'].browse(sorted_jrnl_ids)
        for j in journals:
            filter_inv = []
            for dt in invoices:
                if j.id == dt.get('journal_id'):
                    filter_inv.append({
                    'inv_id': dt.get('inv_id'),
                    'inv_name': dt.get('inv_name'),
                    'inv_date': dt.get('inv_date'),
                    'inv_total': dt.get('inv_total'),
                    'inv_payment': dt.get('inv_payment'),
                    'balance': dt.get('balance'),
                    'inv_items': dt.get('inv_items'),
                    'is_product':dt.get('is_product')
                    })

            total = sum([inv['inv_total'] for inv in filter_inv])
            payment = sum([inv['inv_payment'] for inv in filter_inv])
            jrl_lst.append({
                'journal': j.name,
                'invoices': sorted(filter_inv, key=itemgetter('inv_name')) ,
                'journal_total': total,
                'journal_payment': payment,
                'journal_balance': total + payment,
                'jrnl_seq': 2 if j.type == 'bank' or j.type == 'cash' else 1
            })
        return jrl_lst

    @api.model
    def _get_report_values(self, docids, data=None):
        if not data.get('form') or not self.env.context.get('active_model'):
            raise UserError(
                _("Form content is missing, this report cannot be printed."))

        model = 'partner.detailed.reporting'
        docs = self.env[model].browse(self.env.context.get('active_ids', []))
        result = {
            'doc_ids': docids,
            'doc_model': model,
            'data': data,
            'docs': docs,
            'time': time,
            'partner_details': sorted(self._get_partner_details(docs), key=itemgetter('jrnl_seq')),
            'opening_balance': self._get_opening_balance(docs),
        }
        return result
