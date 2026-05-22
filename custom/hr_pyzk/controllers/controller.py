from zk import ZK
from odoo import _
from odoo.exceptions import UserError
import datetime

class DeviceUsers:
    """
    A class to manage device users and their attendance records.
    """

    @staticmethod
    def get_users(devices):
        """
        Retrieves unique users from multiple devices.

        Args:
            devices (list): List of device objects containing device details.

        Returns:
            list: List of unique user objects.

        Raises:
            UserError: If there is an issue connecting to any device.
        """
        all_users = []
        for device in devices:
            try:
                with ConnectToDevice(device.ip_address, device.port, device.device_password) as conn:
                    users = conn.get_users()
                    all_users.extend(users)
            except UserError as e:
                raise UserError(
                    f"Error retrieving users from device {device.name}: {e}")

        added = set()
        unique_data = []
        for user in all_users:
            if int(user.user_id) not in added:
                added.add(int(user.user_id))
                unique_data.append(user)

        return unique_data

    # @staticmethod
    # def get_attendance(device):
    #     """
    #     Retrieves attendance records from a device.

    #     Args:
    #         device (object): Device object containing device details.

    #     Returns:
    #         list: List of attendance records.

    #     Raises:
    #         UserError: If there is an issue connecting to the device.
    #     """
    #     try:
    #         with ConnectToDevice(device.ip_address, device.port, device.device_password) as conn:
    #             attendances = conn.get_attendance()
    #             device_attendance = [
    #                 [x.user_id, x.timestamp, x.punch, device.id] for x in attendances]
    #     except UserError as e:
    #         raise UserError(
    #             f"Error retrieving attendance from device {device.name}: {e}")

    #     return device_attendance
    
    @staticmethod
    def get_attendance(device):
        """
        Retrieves attendance records from a device within the last 30 days.

        Args:
            device (object): Device object containing device details.

        Returns:
            list: List of filtered attendance records.

        Raises:
            UserError: If there is an issue connecting to the device.
        """
        try:
            date_threshold = datetime.datetime.now() - datetime.timedelta(days=15)

            with ConnectToDevice(device.ip_address, device.port, device.device_password) as conn:
                attendances = conn.get_attendance()
                device_attendance = [
                    [x.user_id, x.timestamp, x.punch, device.id]
                    for x in attendances
                    if date_threshold < x.timestamp
                ]
        except UserError as e:
            raise UserError(
                f"Error retrieving attendance from device {device.name}: {e}"
            )

        return device_attendance

    @staticmethod
    def outputresult(user_punches):
        """
        Processes and outputs user punch records into attendance pairs.

        Args:
            user_punches (list): List of user punch records.

        Returns:
            list: List of user attendance pairs.
        """
        user_clock = []
        initial_number = 1

        for clock in user_punches:
            if clock[2] == initial_number:
                initial_number = clock[2]
                pass
            else:
                user_clock.append(clock)
                initial_number = clock[2]

        # Remove the last entry if it is a punch-in without a corresponding punch-out
        if len(user_clock) != 0 and user_clock[-1][2] == 0:
            del user_clock[-1]

        # Create attendance pairs
        user_attendance = [[i[0], i[1], j[1]]
                        for i, j in zip(user_clock[::2], user_clock[1::2])]

        return user_attendance


class ConnectToDevice:
    """
    Context manager for connecting to a device and ensuring proper cleanup.
    Disables the device during the connection to avoid interference.
    """

    def __init__(self, ip_address, port, device_password):
        """
        Initializes the connection to the device.

        Args:
            ip_address (str): IP address of the device.
            port (int): Port number for the connection.
            device_password (str): Password for the device.

        Raises:
            UserError: If connection to the device fails.
        """
        try:
            self.zk = ZK(ip_address, port, timeout=10,
                         password=device_password)
            self.conn = self.zk.connect()
        except Exception as e:
            error_message = str(e)
            if 'ping' in error_message:
                raise UserError(
                    _("Cannot reach your ZkTeko Device at IP Address: %s! \nPlease check your device connectivity.") % ip_address)
            elif 'packet invalid' in error_message:
                raise UserError(
                    _("Your device is not compatible with our system. Please use a ZkTeko device only."))
            elif 'Unauthenticated' in error_message:
                raise UserError(
                    _("Invalid password! Please check your device password and try again."))
            elif 'invalid literal for int()' in error_message:
                raise UserError(
                    _("Unsupported password type! Only numbers/digits are accepted as a password."))
            elif 'Broken pipe' in error_message:
                raise UserError(
                    _("Network interrupted! \nPlease check your provided IP address and port. \nEnsure you are not trying to connect to a closed port or unreachable IP address."))
            elif 'timed out' in error_message:
                raise UserError(
                    _("Connection timed out! \nSystem cannot reach your device. \nPlease check your device IP address, port, and network connectivity."))
            else:
                raise UserError(_(error_message))

        self.conn.disable_device()

    def __enter__(self):
        """
        Returns the biometric connection.

        Returns:
            conn: Connection object to the device.
        """
        return self.conn

    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Enables the device and closes the connection.
        """
        self.conn.enable_device()
        self.conn.disconnect()
