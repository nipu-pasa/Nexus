from odoo import api, fields, models


class PartnerReport(models.AbstractModel):
    _name = "report.account.partner.report"

    def partner_detailed_transactions(self,partner_id):
        print('query_for_data>>>>>>>>>>>')
        # self.env['account.move.line'].where_calc([('partner_id','=',partner_id)])
        query_get_data = self.env['account.move.line']._where_calc([('partner_id','=',partner_id.id),('parent_state','=','posted')])
        query_get_data=query_get_data.get_sql()
        query = """
            SELECT "account_move_line".id, "account_move_line".date, "account_move_line".move_name,"account_move_line".name, "account_move_line".debit,
            "account_move_line".credit, "account_move_line".balance
            FROM "account_move_line"
            WHERE "account_move_line".partner_id = %s
            AND "account_move_line".parent_state = %s
            ORDER BY "account_move_line".date
        """

        self.env.cr.execute(query,tuple(query_get_data[2]))
        res = self.env.cr.dictfetchall()
        return res
        """('"account_move_line"', '(("account_move_line"."partner_id" = %s) AND ("account_move_line"."parent_state" = %s))', [33, 'posted'])"""