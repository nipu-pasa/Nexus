# -*- coding: utf-8 -*-
# Part of BrowseInfo. See LICENSE file for full copyright and licensing details.

from odoo import fields, models, api, _, tools
from datetime import date, time, datetime
from odoo.tools import DEFAULT_SERVER_DATETIME_FORMAT
from odoo.exceptions import UserError, ValidationError
import logging
_logger = logging.getLogger(__name__)


class POSSession(models.Model):
	_inherit = 'pos.session'


	def _loader_params_res_users(self):
		result = super()._loader_params_res_users()
		result['search_params']['fields'].extend(['is_allow_remove_orders'])
		return result


	def _loader_params_hr_employee(self):
		result = super()._loader_params_hr_employee()
		result['search_params']['fields'].extend(['is_allow_remove_orders'])
		return result