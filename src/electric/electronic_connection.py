from serial.tools import list_ports
from electric.serial_connection import SerialConnection


class ElectronicConnections:
    BAUDRATE = 115200

    @staticmethod
    def connect_camera():
        print("Searching for camera...")

        for port in list_ports.comports():
            if port.vid == 0x1A86 and port.pid == 0x7523:
                print(f"Camera found on {port.device}")

                connection = SerialConnection(
                    port.device,
                    ElectronicConnections.BAUDRATE,
                )

                return connection.connect()

        raise RuntimeError("Camera not found")

    @staticmethod
    def connect_arduino():
        print("Searching for Arduino...")

        for port in list_ports.comports():
            if port.manufacturer and "arduino" in port.manufacturer.lower():
                print(f"Arduino found on {port.device}")

                connection = SerialConnection(
                    port.device,
                    ElectronicConnections.BAUDRATE,
                )

                return connection.connect()

        raise RuntimeError("Arduino not found")
