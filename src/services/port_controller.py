from src.core.serial.port_manager import PortManager


class PortController:

    @staticmethod
    def get_ports():

        return PortManager.get_available_ports()