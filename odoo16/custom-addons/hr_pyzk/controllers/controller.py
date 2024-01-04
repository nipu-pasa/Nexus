from zk import ZK
from odoo import  _
from odoo.exceptions import UserError

class DeviceUsers():

    def get_users(self,devices):
        all_users = []
        all_users.clear()
        for device in devices:
            with ConnectToDevice(device.ip_address, device.port, device.device_password) as conn:
                users = conn.get_users()
                all_users.extend(users)
                added = []
                added.clear()
                unique_data = []
                unique_data.clear()
                for user in all_users:
                    if int(user.user_id) not in added:
                        added.append(int(user.user_id))
                        added.sort()
                        unique_data.append(user)
        return unique_data

    def get_attendance(self,device):
        """
            Function uses to get attendances
        """
        with ConnectToDevice(device.ip_address, device.port, device.device_password) as conn:
            attendances = conn.get_attendance()
            device_attendance = [[x.user_id, x.timestamp, x.punch, device.id] for x in attendances]
        return device_attendance

    def outputresult(self,user_punches):
        user_clock = []
        user_clock.clear()
        user_attendance = []
        user_attendance.clear()
        initial_number = 1

        for clock in user_punches:
            if clock[2] == initial_number:
                initial_number = clock[2]
                pass
            else:
                user_clock.append(clock)
                initial_number = clock[2]

        if len(user_clock) != 0 and user_clock[-1][2] == 0:
            del (user_clock[-1])

        user_attendance = [[i[0], i[1], j[1]] for i, j in zip(user_clock[::2], user_clock[1::2])]

        return user_attendance

class ConnectToDevice(object):
    """
    Class uses to assure connetion to a device and closing of the same
    It is using to disable the device when it is been reading or busy
    """
    def __init__(self, ip_address, port, device_password):
        try:
            zk = ZK(ip_address, port,timeout = 10, password=device_password)
            conn = zk.connect()
        except Exception as e:
            if 'ping' in str(e):
                ping_add=str(ip_address)
                raise UserError(_("Cannot reach to your ZkTeko Device at IP Address: %s! \nPlease Check your ZkTeko Device Connectivity with your system") % ping_add)
            elif 'packet invalid' in str(e):
                raise UserError(_("Your Device is not Compatiable with our system, Please use ZkTeko Device Only"))
            elif 'Unauthenticated' in str(e):
                raise UserError(_("Invalid Password! Please check your device password and try again"))
            elif 'invalid literal for int()' in str(e):
                raise UserError(_("Password Unsupported Type! Only Numbers/Digits are accepted as Password"))            
            elif 'Broken pipe' in str(e):
                raise UserError(_("Network Interrupted! \nPlease check your provided IP Address and Port of your device \nCheck if you're trying to connect to a closed port or an unreachable IP address"))
            elif 'timed out' in str(e):
                raise UserError(_("Connection Time-Out! \nSystem Cannot Reach your device \nPlease check your Device IP Address, Port and Network Connectivity")) 
            else:
                raise UserError(_(e))
        conn.disable_device()
        self.conn = conn

    def __enter__(self):
        """
        return biometric connection
        """
        return self.conn

    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        enable device and close connection
        """
        self.conn.enable_device()  # noqa: W0104