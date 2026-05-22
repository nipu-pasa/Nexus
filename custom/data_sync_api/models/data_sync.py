import xmlrpc.client
import ast
import functools
import logging
from odoo import models, fields, _
from odoo.exceptions import UserError

RES_ID_FIELD = 'res_id'
ID_FIELD = 'id'

_logger = logging.getLogger(__name__)


def handle_errors(func):
    """Decorator to handle errors gracefully and log them."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except xmlrpc.client.Fault as error:
            _logger.error("An XML-RPC Fault occurred: %s", error.faultString)
            raise UserError(_('An error occurred: %s') % error.faultString)
        except UserError as ue:
            _logger.error("UserError occurred: %s", ue)
            raise UserError(_('Error: %s') % ue)
        except Exception as e:
            _logger.exception("An unexpected error occurred: %s", e)
            raise UserError(_('An unexpected error occurred: %s') % e)
    return wrapper


class DataSync(models.Model):
    """Model for defining data synchronization tasks."""
    _name = 'data.sync'
    _description = 'Data Sync'
    _inherit = ['mail.thread']

    name = fields.Char(tracking=True)
    source_model = fields.Many2one(
        'ir.model',
        string='Source Model',
        domain="[('model', 'in', ['res.partner', 'crm.lead', 'sale.order', 'sale.order.line', 'fleet.vehicle.log.services', 'task.line'])]",
        required=True,
        ondelete='cascade',
        tracking=True
    )
    destination_model = fields.Char(string='Destination Model', required=True, tracking=True)
    field_mappings = fields.One2many(
        'data.sync.field.mapping', 'data_sync_id', string='Field Mappings', tracking=True)
    batch_size = fields.Integer(string='Batch Size', default=100, tracking=True)
    last_sync_time = fields.Datetime(string='Last Sync Time')
    fetch_all_records = fields.Boolean(string='Fetch All Records', tracking=True)
    custom_domain = fields.Char(
        string='Custom Domain', help='Custom domain filter for fetching records', tracking=True)

    def _authenticate_api(self):
        """Authenticate API and return API configuration."""
        api_config = self.env['api.config'].search([], limit=1)
        if not api_config:
            raise UserError(
                _('API configuration not found. Please configure API settings.'))
        return api_config

    def _get_last_sync_time(self):
        """Return the last synchronization time."""
        return fields.Datetime.to_string(self.last_sync_time) if self.last_sync_time else False

    def _check_destination_model_exists(self, models_proxy, db, uid, password):
        """Check if destination model exists on the server."""
        model_exists = models_proxy.execute_kw(
            db, uid, password,
            'ir.model',
            'search_count',
            [[('model', '=', self.destination_model)]]
        )
        if not model_exists:
            raise UserError(
                _('Destination model %s does not exist on the server.' % self.destination_model))

    def _check_destination_fields_exist(self, models_proxy, db, uid, password):
        """Check if destination fields exist on the server."""
        field_mappings = self.field_mappings.filtered('destination_field')
        if not field_mappings:
            raise UserError(
                _('No fields selected for synchronization. Please configure field mappings.'))

        # Collect the names of all destination fields
        destination_field_names = field_mappings.mapped('destination_field')

        fields_exist = models_proxy.execute_kw(
            db, uid, password,
            'ir.model.fields',
            'search_read',
            [[('model', '=', self.destination_model),
              ('name', 'in', destination_field_names)]]
        )
        existing_field_names = set(field['name'] for field in fields_exist)
        missing_fields = set(destination_field_names) - existing_field_names
        if missing_fields:
            raise UserError(
                _('Destination fields do not exist on the server: %s' % ', '.join(missing_fields)))

    def _get_domain(self):
        """Return domain for fetching records based on configuration."""
        domain = []
        if self.custom_domain:
            try:
                domain.extend(ast.literal_eval(self.custom_domain))
            except (SyntaxError, ValueError):
                raise UserError(
                    _('Invalid custom domain. Please provide a valid domain expression.'))

        if self.fetch_all_records:
            return domain
        else:
            last_sync_time = self._get_last_sync_time()
            if last_sync_time:
                domain.extend(['|', ('write_date', '>=', last_sync_time),
                               ('create_date', '>=', last_sync_time)])
            return domain

    @handle_errors
    def action_sync_records(self):
        """Action method to synchronize data."""
        self.ensure_one()
        api_config = self._authenticate_api()
        url, db, username, password = (
            api_config.url,
            api_config.database,
            api_config.login,
            api_config.api_key
        )

        common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
        uid = common.authenticate(db, username, password, {})
        if not uid:
            raise UserError(
                _('Authentication failed. Please check API credentials.'))

        models_proxy = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

        source_model = self.source_model.model
        if not source_model:
            raise UserError(_('Please select a source model.'))

        self._check_destination_model_exists(
            models_proxy, db, uid, password)
        self._check_destination_fields_exist(
            models_proxy, db, uid, password)

        domain = self._get_domain()

        field_names = self.field_mappings.mapped('source_field.name')
        all_records = self.env[source_model].search_read(
            domain, field_names, order='id asc')

        # Batch processing
        batch_size = self.batch_size
        for i in range(0, len(all_records), batch_size):
            batch_records = all_records[i:i + batch_size]
            transformed_records = []
            for record in batch_records:
                transformed_record = self.transform_record(
                    record, self.field_mappings, models_proxy, db, uid, password)
                transformed_records.append(transformed_record)

            # Process transformed records
            self._process_transformed_records(
                transformed_records, models_proxy, db, uid, password)

        self.last_sync_time = fields.Datetime.now()

        count = len(all_records)
        if count > 0:
            return self.display_notification(_('Sync Successful'), _('Successfully synchronized %s record(s) with the API server.', count), 'info')
        else:
            return self.display_notification(_('Sync Failed'), _('No records were found to synchronize.'), 'warning')

    def _process_transformed_records(self, transformed_records, models_proxy, db, uid, password):
        """Process transformed records by creating or updating records in the destination model."""
        create_records = []
        write_records = []

        api_config = self._authenticate_api()
        dealer_id = api_config.client_id
        res_model = self.source_model.model

        for transformed_record in transformed_records:
            res_id = transformed_record.get(RES_ID_FIELD)
            existing_record = None

            if res_id:
                existing_record = models_proxy.execute_kw(
                    db, uid, password,
                    self.destination_model,
                    'search',
                    [[(RES_ID_FIELD, '=', res_id)]]
                )
            if existing_record:
                transformed_record[ID_FIELD] = existing_record[0]
            else:
                transformed_record.pop(ID_FIELD, None)

            transformed_record['dealer_id'] = dealer_id
            transformed_record['res_model'] = res_model

            if ID_FIELD not in transformed_record:
                create_records.append(transformed_record)
            else:
                write_records.append(
                    (transformed_record.pop(ID_FIELD), transformed_record))

        if create_records:
            models_proxy.execute_kw(
                db, uid, password, self.destination_model, 'create', [create_records])
        if write_records:
            for rec_id, rec_data in write_records:
                models_proxy.execute_kw(
                    db, uid, password, self.destination_model, 'write', [[rec_id], rec_data])

    @handle_errors
    def transform_record(self, record=None, field_mappings=None, models_proxy=None, db=None, uid=None, password=None):
        data = {}
        source_model = self.source_model.model
        source_fields = self.env['ir.model.fields'].search([
            ('model', '=', source_model),
            ('name', 'in', list(record.keys()))
        ]).filtered(lambda f: f.name in record)

        field_mapping_dict = {
            mapping.source_field.name: mapping.destination_field for mapping in field_mappings
        }

        for field_name, field_value in record.items():
            source_field = source_fields.filtered(
                lambda f: f.name == field_name)
            if not source_field:
                data[field_name] = field_value
                continue

            source_field_subfield = next(
                (mapping.source_field_subfield for mapping in field_mappings if mapping.source_field == source_field), None
            )

            if source_field.ttype == 'many2one':
                comodel_name = source_field.relation
                comodel_value = field_value[0] if isinstance(
                    field_value, tuple) else field_value
                subfield_value = False

                if not comodel_value:
                    data[field_mapping_dict.get(
                        field_name, field_name)] = subfield_value
                elif source_field_subfield and source_field_subfield != ID_FIELD:
                    subfield_value = self.env[comodel_name].browse(
                        comodel_value).read([source_field_subfield])
                    if not subfield_value:
                        raise UserError(
                            f"The specified subfield '{source_field_subfield}' does not exist in the '{comodel_name}' model.")
                    subfield_value = subfield_value[0][source_field_subfield]
                    if isinstance(subfield_value, tuple):
                        subfield_value = subfield_value[1]
                else:
                    destination_model = self.env['data.sync'].search(
                        [('source_model.model', '=', comodel_name)], limit=1).destination_model
                    if not destination_model:
                        raise UserError(
                            f"No data synced for '{destination_model}'. Please synchronize the it first.")
                    data_record = models_proxy.execute_kw(
                        db, uid, password,
                        destination_model,
                        'search_read',
                        [[(RES_ID_FIELD, '=', comodel_value)]],
                        {'fields': [ID_FIELD], 'limit': 1}
                    )
                    if not data_record:
                        raise UserError(
                            f"No data found for '{destination_model}' with Res ID '{comodel_value}'. Please synchronize the related record first.")
                    subfield_value = data_record[0][ID_FIELD]

                data[field_mapping_dict.get(
                    field_name, field_name)] = subfield_value

            elif source_field.ttype == 'many2many':
                # Handling Many2Many fields
                comodel_name = source_field.relation
                if isinstance(field_value, list):
                    comodel_ids = field_value[0]
                    if comodel_ids:
                        destination_model = self.env['data.sync'].search(
                            [('source_model.model', '=', comodel_name)], limit=1).destination_model
                        if not destination_model:
                            raise UserError(
                                f"No data synced for '{comodel_name}'. Please synchronize the it first.")
                        data_records = models_proxy.execute_kw(
                            db, uid, password,
                            destination_model,
                            'search_read',
                            [[(RES_ID_FIELD, 'in', comodel_ids)]],
                            {'fields': [ID_FIELD]}
                        )
                        if not data_records:
                            raise UserError(
                                f"No data found for '{destination_model}' with Res IDs '{comodel_ids}'. Please synchronize the related records first.")
                        data[field_mapping_dict.get(
                            field_name, field_name)] = [(6, 0, [rec[ID_FIELD] for rec in data_records])]
                    else:
                        data[field_mapping_dict.get(
                            field_name, field_name)] = [(5, 0, 0)]
                else:
                    data[field_mapping_dict.get(
                        field_name, field_name)] = False

            elif source_field.ttype == 'one2many':
                # Handling One2Many fields
                raise UserError(
                    "One2Many field handling is not implemented yet.")

            else:
                # For other field types, simply map the value
                data[field_mapping_dict.get(
                    field_name, field_name)] = field_value
        return data

    def display_notification(self, title, message, notification_type='info'):
        """Display notification."""
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': title,
                'message': message,
                'sticky': False,
                'type': notification_type
            }
        }

    @handle_errors
    def dynamic_field_mapping(self):
        # Method to dynamically map fields between source and destination models
        api_config = self._authenticate_api()
        url, db, username, password = (
            api_config.url,
            api_config.database,
            api_config.login,
            api_config.api_key
        )

        common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
        uid = common.authenticate(db, username, password, {})
        models_proxy = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

        # Get fields from destination model using RPC call
        destination_model_fields = models_proxy.execute_kw(
            db, uid, password,
            'ir.model.fields',
            'search_read',
            [[('model', '=', self.destination_model)]],
            {'fields': ['name', 'ttype']}
        )
        destination_field_info = {
            field['name']: field['ttype'] for field in destination_model_fields}

        # Get source model fields dynamically
        source_model_fields = self.env['ir.model.fields'].search([
            ('model', '=', self.source_model.model),
            ('name', 'not in', ['__last_update', 'create_date',
                                'create_uid', 'display_name', 'write_date', 'write_uid']),
            ('ttype', 'not in', ['one2many'])
        ], order='name asc')

        field_mappings = []
        for source_field in source_model_fields:
            if source_field.name in destination_field_info:
                # Only map fields whose name matches in source and destination models
                field_mapping_vals = {
                    'source_field': source_field.id,
                    'destination_field': source_field.name,
                    'data_sync_id': self.id,
                }
                # Map field 'id' with 'res_id'
                if source_field.name == ID_FIELD:
                    field_mapping_vals['destination_field'] = RES_ID_FIELD

                if source_field.ttype == 'many2one':
                    if destination_field_info[source_field.name] == 'many2one':
                        field_mapping_vals['source_field_subfield'] = ID_FIELD
                    else:
                        comodel = self.env[source_field.relation]
                        if hasattr(comodel, '_rec_name'):
                            field_mapping_vals['source_field_subfield'] = getattr(
                                comodel, '_rec_name')
                field_mappings.append((0, 0, field_mapping_vals))

        # Create field mappings dynamically
        self.field_mappings.unlink()
        self.field_mappings = field_mappings


class DataSyncFieldMapping(models.Model):
    """Model for defining field mappings between source and destination models."""
    _name = 'data.sync.field.mapping'
    _description = 'Data Sync Field Mapping'

    data_sync_id = fields.Many2one('data.sync', string='Data Sync')
    source_field = fields.Many2one('ir.model.fields', string='Source Field')
    source_field_subfield = fields.Char(
        string='Source Field Subfield', help='Specify subfield of Many2one field')
    destination_field = fields.Char(string='Destination Field')
