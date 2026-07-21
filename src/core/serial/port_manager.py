from serial.tools import list_ports


class PortManager:

    @staticmethod
    def get_available_ports():

        ports = list_ports.comports()

        return [port.device for port in ports]