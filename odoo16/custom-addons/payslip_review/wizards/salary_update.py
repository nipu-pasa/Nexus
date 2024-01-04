from odoo import fields, models, _


class IncreaseSalaryWizard(models.TransientModel):
    _name = "increase.salary.wizard"
    _description = 'Salary Increase Wizard'

    prev_sal = fields.Float('Previous Salary')
    add_sal = fields.Float('Additional Salary', required=True)
    effective_date = fields.Date('Effective Date', required=True)

    def action_increase_salary(self):
        active_contract = self.env['hr.contract'].browse(
            self._context.get('active_id'))

        if active_contract and self.add_sal > 0.0 and self.effective_date:
            new_sal_incr = self.env['sal.increase.line'].create({
                'add_sal': self.add_sal,
                'prev_sal': active_contract.wage,
                'effective_date': self.effective_date,
                'contract_id': active_contract.id,
            })

            if new_sal_incr:
                new_sal_incr.increase_salary()
