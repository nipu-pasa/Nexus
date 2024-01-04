from odoo import fields, models, _
from odoo import exceptions
import tempfile
import binascii

import logging
_logger = logging.getLogger(__name__)

try:
    import xlrd
except ImportError:
    _logger.debug('Cannot `import xlrd`.')
    
class MassIncreaseSalaryWizard(models.Model):
    _name = 'mass.increase.salary'
    _description = 'Mass Salary Increase'
    _rec_name = 'contract_id'

    contract_id = fields.Many2one(
        'hr.contract', string='Contract Reference', required=True)
    add_sal = fields.Float('Additional Salary')
    effective_date = fields.Date('Effective Date')
    salary_wizard_id = fields.Many2one('salary.wizard', 'Wizard')
    
    
class SalaryWizard(models.Model):
    _name = "salary.wizard"
    _description = 'Mass Salary Increase Wizard'

    mass_salary_ids = fields.One2many(
        'mass.increase.salary', 'salary_wizard_id')
    file_import = fields.Binary("Import 'xlsx' File", help="*Import a list of Contract from a xlsx file \n *Only xlsx files is allowed"
                                "\n *The xlsx file must contain a row header namely 'Contract Reference'")
    file_name = fields.Char("file name")

    def _get_contract_id(self, contract_ref):
        contract = self.env['hr.contract'].search(
            [('name', '=', contract_ref), ('state', '=', 'open')])
        return contract.id

    def _import_xlsx_data(self, sheet):
        data_list = []
        no_data_list = []

        keys = sheet.row_values(0)
        values = [sheet.row_values(i) for i in range(1, sheet.nrows)]

        for value in values:
            line_data = dict(zip(keys, value))
            contract_id = self._get_contract_id(
                line_data.get('Contract Reference'))

            if contract_id:
                data_list.append((0, 0, {
                    'contract_id': contract_id,
                    'add_sal': line_data.get('Additional Salary'),
                    'effective_date': line_data.get('Effective Date'),
                }))
            else:
                no_data_list.append(line_data.get('Contract Reference'))

        return data_list, no_data_list

    def input_file(self):
        if not self.file_import:
            return False

        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as fp:
                fp.write(binascii.a2b_base64(self.file_import))
                fp.seek(0)
                workbook = xlrd.open_workbook(fp.name)
                sheet = workbook.sheet_by_index(0)
        except Exception:
            raise exceptions.Warning(_("Invalid file!"))

        data_list, no_data_list = self._import_xlsx_data(sheet)

        if no_data_list:
            raise exceptions.Warning(
                _('The following Contract References have no records: %s' % (no_data_list)))

        self.mass_salary_ids = data_list

        view = self.env.ref('payslip_review.wizard_mass_salary_increase')
        return {
            'name': _('Update Salary'),
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'salary.wizard',
            'res_id': self.id,
            'view_id': view.id,
            'views': [(view.id, 'form')],
            'target': 'new',
        }

    def action_mass_increase_salary(self):
        for rec in self.mass_salary_ids:
            new_sal_incr = self.env['sal.increase.line'].create({
                'add_sal': rec.add_sal,
                'prev_sal': rec.contract_id.wage,
                'effective_date': rec.effective_date,
                'contract_id': rec.contract_id.id,
            })
            rec.unlink()
            if new_sal_incr:
                new_sal_incr.increase_salary()

        self.unlink()