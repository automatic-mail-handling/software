import serial
import time
from electric.connection_state import ConnectionState


class SerialConnection:
    def __init__(self, port: str, baudrate: int):
        self.port = port
        self.baudrate = baudrate

        self.serial = None
        self.state = ConnectionState.DISCONNECTED

    def connect(self):
        try:
            self.state = ConnectionState.CONNECTING
            self.serial = serial.Serial(
                self.port,
                self.baudrate,
                timeout=1,
            )

            self.clear_input_buffer()

            self.state = ConnectionState.CONNECTED

            print(f"Connected: {self.port}")

            return self

        except Exception as e:
            self.state = ConnectionState.DISCONNECTED
            print(f"Connection failed: {e}")
        return None

    def disconnect(self):
        if self.serial and self.serial.is_open:
            self.serial.close()

        self.state = ConnectionState.DISCONNECTED

    def reconnect(self):
        print(f"Reconnecting {self.port}...")

        self.disconnect()

        return self.connect()

    def health_check(self):
        try:
            healthy = self.serial is not None and self.serial.is_open

            self.state = (
                ConnectionState.CONNECTED if healthy else ConnectionState.DISCONNECTED
            )

            return healthy

        except Exception:
            self.state = ConnectionState.DISCONNECTED
            return False

    def clear_input_buffer(self):
        if self.serial:
            self.serial.reset_input_buffer()

    def clear_output_buffer(self):
        if self.serial:
            self.serial.reset_output_buffer()

    def write(self, data: bytes):
        if not self.health_check():
            raise RuntimeError(f"{self.port} is disconnected")

        self.serial.write(data)
        self.serial.flush()

    def read(self, size: int = 1):
        if not self.health_check():
            raise RuntimeError(f"{self.port} is disconnected")

        return self.serial.read(size)

    def wait_for_header(
        self,
        header: bytes,
    ):

        buffer = bytearray()

        while True:
            b = self.read(1)

            if not b:
                continue

            buffer += b

            if len(buffer) > len(header):
                buffer = buffer[-len(header) :]

            if buffer == header:
                return True

        return False
