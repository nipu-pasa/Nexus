import logging
import json
import datetime
from http import HTTPStatus
from odoo import http, _

logger = logging.getLogger(__name__)


def truncate_response_content(response_content, max_length=200):
    """
    Truncate the response content to a maximum length.

    :param response_content: Response content to be truncated.
    :param max_length: Maximum length of the truncated content.
    :return: Truncated content.
    """
    if len(response_content) > max_length:
        return f"{response_content[:max_length]}... (truncated)"
    return response_content


def api_key_required(func):
    def wrapper(*args, **kwargs):
        api_key = kwargs.get('api_key')
        if not api_key:
            return args[0].error_response("Authentication Error", "API key missing", HTTPStatus.UNAUTHORIZED.value)

        api_key_record = args[0].check_api_key(api_key)
        if not api_key_record:
            return args[0].error_response("Authentication Error", "Invalid API key", HTTPStatus.UNAUTHORIZED.value)

        try:
            result = func(*args, **kwargs, api_key_record=api_key_record)
            return result
        except ValueError as ve:
            error_message = f"Invalid parameter value: {ve}"
            return args[0].error_response("Invalid Parameter", error_message, HTTPStatus.BAD_REQUEST.value)
        except Exception as e:
            error_message = f"An error occurred while processing the request: {e}"
            logger.exception(error_message)
            return args[0].error_response("Server Error", error_message, HTTPStatus.INTERNAL_SERVER_ERROR.value)

    return wrapper


class HrEmployeeApiController(http.Controller):

    @staticmethod
    def format_date(date):
        """
        Format the date if it is a valid date.

        :param date: Date as a date object or string.
        :return: Formatted date or an empty string if not valid.
        """
        if date:
            if isinstance(date, datetime.date):
                return date.strftime("%Y-%m-%d")
            elif isinstance(date, str) and date.lower() != 'false':
                try:
                    parsed_date = datetime.datetime.strptime(date, "%Y-%m-%d")
                    return parsed_date.strftime("%Y-%m-%d")
                except ValueError:
                    return 'N/A'
        return 'N/A'

    @staticmethod
    def get_employee_image_url(employee):
        """
        Get the employee image URL.

        :param employee: hr.employee record.
        :return: Image URL or placeholder if no image is available.
        """
        if employee.image_1920:
            return f"data:image/png;base64,{employee.image_1920.decode()}"
        else:
            return "Image not Found!!"

    @staticmethod
    def error_response(error_type, error_message, status_code):
        """
        Generate an invalid JSON response.

        :param error_type: Type of error.
        :param error_message: Error message.
        :param status_code: HTTP status code.
        :return: JSON response.
        """
        return http.Response(
            json.dumps({'status': 'error', 'error_type': error_type,
                        'error_message': error_message}),
            content_type='application/json;charset=utf-8',
            status=status_code
        )

    @staticmethod
    def valid_response(data, status_code, api_key_record, request_method, endpoint, request_params):
        """
        Generate a valid JSON response and log the API call.

        :param data: Response data.
        :param status_code: HTTP status code.
        :param api_key_record: API key record.
        :param request_method: Request method.
        :param endpoint: API endpoint.
        :param request_params: Request parameters.
        :return: JSON response.
        """

        truncated_content = truncate_response_content(json.dumps(data))

        # Log the API call after sending the response
        api_key_record.log_api_call(
            http.request.httprequest.remote_addr,
            request_method,
            endpoint,
            request_params,
            status_code,
            truncated_content,  # Response data as JSON string
            None,  # No user info for valid response
            None  # No error details for valid response
        )

        return http.Response(
            json.dumps({'status': 'success', 'data': data}),
            content_type='application/json;charset=utf-8',
            status=status_code
        )

    @staticmethod
    def invalid_response(error_type, error_message, status_code, api_key_record, request_method, endpoint, request_params, error_details):
        """
        Generate an invalid JSON response and log the API call.

        :param error_type: Type of error.
        :param error_message: Error message.
        :param status_code: HTTP status code.
        :param api_key_record: API key record.
        :param request_method: Request method.
        :param endpoint: API endpoint.
        :param request_params: Request parameters.
        :param error_details: Details of the error.
        :return: JSON response.
        """
        # Log the API call after sending the response
        api_key_record.log_api_call(
            http.request.httprequest.remote_addr,
            request_method,
            endpoint,
            request_params,
            status_code,
            None,  # No response content for error response
            None,  # No user info for error response
            error_details
        )

        return http.Response(
            json.dumps({'status': 'error', 'error_type': error_type,
                        'error_message': error_message}),
            content_type='application/json;charset=utf-8',
            status=status_code
        )

    @staticmethod
    def check_api_key(api_key):
        """
        Check if the API key is valid.

        :param api_key: API key provided in the request.
        :return: API key record if valid, None otherwise.
        """
        return http.request.env['api.keys'].sudo().search([('key', '=', api_key)], limit=1)

    @http.route("/api/v1/get-employee-details", methods=["GET"], type="http", auth="public")
    @api_key_required
    def get_employee_details_api(self, api_key_record, **params):
        """
        Retrieve employee details via API with optional limit and filters.

        :param params: Request parameters containing API key, limit, sort_by, and filter_by.
                       filter_by can contain company_id, department_id, and name filters.
        :return: JSON response with employee details.
        """
        try:

            offset = int(params.get("offset", 0))
            limit = int(params.get("limit", 0))

            if offset < 0:
                raise ValueError("Offset cannot be negative.")
            if limit < 0:
                raise ValueError("Limit cannot be negative.")

            sort_by = params.get("sort_by", "name")
            if sort_by not in ['name', 'birthday', 'designation']:
                raise ValueError("Invalid sort_by parameter.")

            filter_by = json.loads(params.get("filter_by", "{}"))
            if not isinstance(filter_by, dict):
                raise ValueError("Invalid filter_by parameter format.")

            domain = []
            if filter_by:
                if 'name' in filter_by:
                    domain.append(('name', 'ilike', filter_by['name']))
                if 'company_id' in filter_by:
                    if not isinstance(filter_by['company_id'], int):
                        raise ValueError(
                            "company_id parameter must be a integer.")
                    domain.append(('company_id', '=',
                                  filter_by['company_id']))
                if 'department_id' in filter_by:
                    if not isinstance(filter_by['department_id'], int):
                        raise ValueError(
                            "department_id parameter must be a integer.")
                    domain.append(('department_id', '=',
                                  filter_by['department_id']))

                today = datetime.date.today()
                if 'birthday_today' in filter_by:
                    if not isinstance(filter_by['birthday_today'], bool):
                        raise ValueError(
                            "birthday_today parameter must be a boolean.")
                    if filter_by['birthday_today']:
                        today = datetime.date.today()
                        domain.append(('birthday', '!=', False))
                        domain.append(
                            ('birthday', 'like', f"%-{today.month:02d}-{today.day:02d}"))

                if 'join_today' in filter_by:
                    if not isinstance(filter_by['join_today'], bool):
                        raise ValueError(
                            "join_today parameter must be a boolean.")
                    if filter_by['join_today']:
                        today = datetime.date.today()
                        domain.append(('service_start_date', '!=', False))
                        domain.append(
                            ('service_start_date', 'like', f"%-{today.month:02d}-{today.day:02d}"))

            employees = http.request.env['hr.employee'].sudo().search(
                domain, order=sort_by, offset=offset, limit=limit)

            employee_list = [
                {
                    'name': employee.name,
                    'dob': self.format_date(employee.birthday),
                    'join date': self.format_date(employee.service_start_date),
                    'designation': employee.job_id.name or 'N/A',
                    'image': self.get_employee_image_url(employee),
                }
                for employee in employees
            ]

            response_data = {'employees': employee_list}

            return self.valid_response(response_data, HTTPStatus.OK.value, api_key_record, http.request.httprequest.method, http.request.httprequest.path, params)

        except ValueError as ve:
            error_message = str(ve)
            logger.error(f"ValueError occurred: {error_message}")
            return self.invalid_response("Invalid Parameter", error_message, HTTPStatus.BAD_REQUEST.value, api_key_record, http.request.httprequest.method, http.request.httprequest.path, params, None)
        except Exception as e:
            error_message = str(e)
            logger.exception(f"Exception occurred: {error_message}")
            return self.invalid_response("Server Error", error_message, HTTPStatus.INTERNAL_SERVER_ERROR.value, api_key_record, http.request.httprequest.method, http.request.httprequest.path, params, None)
