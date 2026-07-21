import serial.tools.list_ports

class DeviceManager:

    def __init__(self):
        pass

    def get_ports(self):

        ports = []
        available_ports = serial.tools.list_ports.comports()
        for port in available_ports:
            ports.append(port.device)
        return ports
                                 