import struct
from pathlib import Path
from datetime import datetime

import cv2


class CameraControl:
    @staticmethod
    def take_picture(connection):
        if connection is None:
            raise RuntimeError("No camera connection")

        connection.clear_input_buffer()

        connection.write(b"CAPTURE\n")

        return CameraControl.receive_and_save_image(connection)

    @staticmethod
    def receive_and_save_image(connection):
        if connection is None:
            raise RuntimeError("No camera connection")

        print("Waiting for image...")

        if not connection.wait_for_header(
            b"IMG",
        ):
            raise RuntimeError("Image header not received")

        length_bytes = connection.read(4)

        if len(length_bytes) != 4:
            raise RuntimeError(
                f"Expected 4-byte length header, got {len(length_bytes)}"
            )

        length = struct.unpack(
            "<I",
            length_bytes,
        )[0]

        print(f"Receiving {length} bytes")

        image_data = bytearray()

        while len(image_data) < length:
            chunk = connection.read(
                min(
                    4096,
                    length - len(image_data),
                )
            )

            if not chunk:
                raise RuntimeError(
                    f"Transfer stopped at {len(image_data)}/{length} bytes"
                )

            image_data.extend(chunk)

        output_dir = Path("output_image")
        history_dir = output_dir / "history"

        output_dir.mkdir(exist_ok=True)
        history_dir.mkdir(exist_ok=True)

        current_image = output_dir / "image.jpg"

        if current_image.exists():
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

            history_image = history_dir / f"{timestamp}.jpg"

            current_image.rename(history_image)

            print(f"Archived previous image -> {history_image}")

        with open(current_image, "wb") as f:
            f.write(image_data)

        print(f"Saved {current_image}")

        return cv2.imread(str(current_image))
