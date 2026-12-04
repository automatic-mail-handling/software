sudo pacman -S python-picamera2

import io
import struct
import serial

from picamera2 import Picamera2

camera = Picamera2()

config = camera.create_still_configuration()
camera.configure(config)

camera.start()

ser = serial.Serial(
    "/dev/ttyGS0",      # or USB serial adapter
    3000000
)

while True:

    command = ser.readline().decode().strip()

    if command == "CAPTURE":

        buffer = io.BytesIO()

        camera.capture_file(
            buffer,
            format="jpeg"
        )

        image_data = buffer.getvalue()

        ser.write(b"IMG")
        ser.write(
            struct.pack(
                "<I",
                len(image_data)
            )
        )

        ser.write(image_data)

        print(
            f"Sent {len(image_data)} bytes"
        )
