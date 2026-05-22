# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class SurveyQuestion(models.Model):
    _inherit = 'survey.question'

    triggering_answer_id = fields.Many2many(
        'survey.question.answer',
        'survey_question_triggering_answer_rel',
        'question_id',
        'answer_id',
        string="Triggering Answers",
        copy=False,
        compute="_compute_triggering_answer_id",
        store=True,
        readonly=False,
        help="Answers that will trigger the display of the current question.",
        domain="[('question_id', '=', triggering_question_id)]"
    )

    @api.depends('triggering_question_id')
    def _compute_triggering_answer_id(self):
        """Reset the triggering answers if the triggering question is unset or changed."""
        for question in self:
            if not question.triggering_question_id or any(answer.question_id != question.triggering_question_id for answer in question.triggering_answer_id):
                question.triggering_answer_id = [(5, 0, 0)]
