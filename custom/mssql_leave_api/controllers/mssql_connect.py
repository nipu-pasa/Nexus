import pyodbc
from odoo import _
from odoo.exceptions import UserError
import logging

logger = logging.getLogger(__name__)


class LeaveDataManager:
    """
    Manages retrieval of leave records from MSSQL.
    """

    @staticmethod
    def get_leave_records(api_config, employees):
        """
        Retrieves leave records from the MSSQL database based on the leave api configuration.

        Args:
            api_config (APIConfig): The configuration object containing connection details.

        Returns:
            list: A list of tuples representing the leave data.

        Raises:
            UserError: If there is an issue connecting to the MSSQL database or executing the query.
        """

        try:
            with MSSQLConnectionManager(
                api_config.server,
                api_config.port,
                api_config.user,
                api_config.password,
                api_config.database
            ) as connection:
                cursor = connection.cursor()
                query = "SELECT emp_id, leave_date, remarks FROM leave_ledger WHERE leave_date >= ? AND emp_id IN ({})".format(
                    ",".join(str(emp.emp_id) for emp in employees)
                )
                cursor.execute(query, api_config.date_threshold)
                leave_records = cursor.fetchall()
                return leave_records

        except pyodbc.Error as error:
            raise UserError(_("Error retrieving records: %s") % error)


class MSSQLConnectionManager:
    """
    Manages MSSQL database connections using a context manager.
    """

    def __init__(self, server, port, username, password, database):
        """
        Initializes the MSSQLConnectionManager with connection details.

        Args:
            server (str): The database server address.
            port (int): The port number for the database connection.
            username (str): The username for the database connection.
            password (str): The password for the database connection.
            database (str): The name of the database to connect to.

        Raises:
            UserError: If the connection to the database fails.
        """
        self.connection_string = self._build_connection_string(
            server, port, username, password, database
        )
        try:
            self.connection = pyodbc.connect(self.connection_string)
        except pyodbc.Error as error:
            raise UserError(_("Unable to connect to MSSQL: %s") % error)

    @staticmethod
    def _build_connection_string(server, port, username, password, database):
        """
        Constructs the connection string for MSSQL database.

        Args:
            server (str): The database server address.
            port (int): The port number for the database connection.
            username (str): The username for the database connection.
            password (str): The password for the database connection.
            database (str): The name of the database.

        Returns:
            str: A formatted connection string.
        """
        return f'''
        DRIVER={{ODBC Driver 17 for SQL Server}};
        SERVER={server},{port};
        UID={username};
        PWD={password};
        DATABASE={database};
        Encrypt=yes;
        TrustServerCertificate=yes;
        '''

    def __enter__(self):
        """
        Enters the runtime context and returns the database connection.

        Returns:
            pyodbc.Connection: The active database connection.
        """
        return self.connection

    def __exit__(self, exc_type, exc_value, traceback):
        """
        Exits the runtime context and ensures the database connection is closed.
        """
        if self.connection:
            self.connection.close()
            logger.info("MSSQL database connection closed.")
