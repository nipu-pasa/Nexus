from odoo import models, api, _
from odoo.tools import is_html_empty
from collections import defaultdict
import logging
_logger = logging.getLogger(__name__)


class Survey(models.Model):
    _inherit = 'survey.survey'

    def _get_pages_and_questions_to_show(self):
        """Filter question_and_pages_ids to include only valid pages and questions.

        Pages are invalid if they have no description. Questions are invalid if
        they are conditional and all their triggers are invalid.
        Triggers are invalid if they:
          - Are a page (not a question)
          - Have the wrong question type (`simple_choice` and `multiple_choice` are supported)
          - Are misplaced (positioned after the conditional question)
          - They are themselves conditional and were found invalid
        """
        self.ensure_one()
        invalid_questions = self.env['survey.question']
        questions_and_valid_pages = self.question_and_page_ids.filtered(
            lambda question: not question.is_page or not is_html_empty(question.description))

        for question in questions_and_valid_pages.filtered(lambda q: q.triggering_answer_id).sorted():
            for trigger in question.triggering_question_id:
                if (trigger not in invalid_questions
                        and not trigger.is_page
                        and trigger.question_type in ['simple_choice', 'multiple_choice']
                        and (trigger.sequence < question.sequence
                             or (trigger.sequence == question.sequence and trigger.id < question.id))):
                    break
            else:
                # No valid trigger found
                invalid_questions |= question
        return questions_and_valid_pages

    def _get_conditional_maps(self):
        triggering_answers_by_question = defaultdict(
            lambda: self.env['survey.question.answer'])
        triggered_questions_by_answer = defaultdict(
            lambda: self.env['survey.question'])
        for question in self.question_ids:
            triggering_answers_by_question[question] |= question.triggering_answer_id

            for triggering_answer_id in question.triggering_answer_id:
                triggered_questions_by_answer[triggering_answer_id] |= question

        return triggering_answers_by_question, triggered_questions_by_answer


class SurveyUserInput(models.Model):
    _inherit = "survey.user_input"

    def _get_inactive_conditional_questions(self):
        triggering_answer_by_question, triggered_questions_by_answer, selected_answers = self._get_conditional_values()
        inactive_questions = self.env['survey.question']

        for answer, triggered_questions in triggered_questions_by_answer.items():
            if answer not in selected_answers:
                for question in triggered_questions:
                    triggering_answers = triggering_answer_by_question.get(
                        question, [])
                    if not any(ans in selected_answers for ans in triggering_answers):
                        inactive_questions |= question
        return inactive_questions
