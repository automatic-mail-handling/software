import subprocess
from pathlib import Path

import cv2

from electric.camera_control import CameraControl
from electric.arduino_control import ArduinoControl
from electric.electronic_connection import ElectronicConnections

from image_processing.picture_processor import PictureProcessor

from ocr.tesseract import Tesseract

from result_processing.result_processor import ResultProcessor


def capture_image(camera, camera_connection):
    image = camera.take_picture(camera_connection)

    if image is None:
        raise RuntimeError("Failed to capture image")

    return image


def preprocess_image(image):
    # image = PictureProcessor.crop_to_text(image)
    image = PictureProcessor.cv2_to_pil(image)
    # image = PictureProcessor.apply_filters(image)

    return image


def process_with_tesseract(image):
    image = preprocess_image(image)

    PictureProcessor.save_debug(
        image,
        "tesseract_debug.png",
    )

    print("Extracting Text...")

    text, confidence, word_data = Tesseract.image_to_text_with_confidence(image)

    print("Handing it to Result Matching")

    return text


def process_with_tesseract_big_output(image):
    image = preprocess_image(image)

    PictureProcessor.save_debug(
        image,
        "tesseract_debug.png",
    )

    text, confidence, word_data = Tesseract.image_to_text_with_confidence(image)

    print("\n=== TESSERACT RESULT ===")
    print(f"Text       : {text}")
    print(f"Confidence : {confidence:.1f}%")
    print()

    for word, conf in word_data:
        print(f"{word:<20} {conf:>3}%")

    print("========================\n")

    print("Handing it to Result Matching")
    print()

    ResultProcessor().process_text_extraction_output(text)


def process_with_trocr(image):
    from ocr.trocr import TrOCR

    image = preprocess_image(image)

    PictureProcessor.save_debug(
        image,
        "trocr_debug.png",
    )

    text = TrOCR.image_to_text(image)

    print("\n--- TrOCR Result ---")
    print(repr(text))
    print("--------------------\n")


def open_latest_image():
    subprocess.run(
        [
            "xdg-open",
            str(Path("output_image/image.jpg").resolve()),
        ],
        check=False,
    )


def pre_menu():

    arduino_connection = None
    camera_connection = None

    while True:
        print("\n========================")
        print("1 - Process printed sample")
        print("2 - Connect to Electronics")
        print("3 - Debug result matching")
        print("q - Quit")
        print("========================")

        choice = input("Select option: ").strip().lower()

        try:
            if choice == "1":
                print("\nLoading sample...")

                image = cv2.imread("output_image/history/2026-11-05_12-31-56.jpg")

                if image is None:
                    print("Could not load image.")
                    continue

                process_with_tesseract_big_output(image)

            elif choice == "2":
                print("\nConnecting to Electronics...")

                arduino_connection = ElectronicConnections.connect_arduino()

                camera_connection = ElectronicConnections.connect_camera()

                camera = CameraControl()
                arduino = ArduinoControl()

                menu(
                    camera,
                    arduino,
                    camera_connection,
                    arduino_connection,
                )

            elif choice == "3":
                while True:
                    choice = input("Choose a string to test (q to quit): ").strip()

                    if choice.lower() == "q":
                        break

                    ResultProcessor().debug_compare_algorithms(choice)

            elif choice == "q":
                print("Exiting...")
                break

            else:
                print("Invalid option.")

        except Exception as e:
            print(f"\nError: {e}\n")


def menu(
    camera,
    arduino,
    camera_connection,
    arduino_connection,
):

    while True:
        print("\n========================")
        print("-- Run the whole process")
        print("0 - Run full system")
        print()

        print("-- Camera Debugging --")
        print("1 - Take image and show")
        print()

        print("-- OCR Debugging --")
        print("2 - Take image and process with Tesseract")
        print("3 - Take image and process with TrOCR")
        print("4 - Process printed sample")
        print()

        print("-- Electronics Debugging --")
        print("5 - Test Arduino control")
        print()

        print("q - Quit")
        print("========================")

        choice = input("Select option: ").strip().lower()

        try:
            if choice == "0":
                print("\nStarting program")

                while True:
                    print("Waiting for START button...")

                    arduino_connection.wait_for_header(
                        b"START",
                    )

                    for attempt in range(3):
                        text = retake_and_process(camera, camera_connection)

                        compartment = ResultProcessor().process_text_extraction_output(
                            text
                        )

                        if compartment != "11":
                            break

                        print(f"Match failed. Retrying ({attempt + 1}/3)...")
                    else:
                        print("Failed after 3 attempts.")
                        compartment = "11"

                    ArduinoControl.i_like_to_move_it_move_it(
                        arduino_connection,
                        compartment,
                    )

            elif choice == "1":
                print("\nCapturing image...")

                capture_image(
                    camera,
                    camera_connection,
                )

                open_latest_image()

            elif choice == "2":
                print("\nCapturing image...")

                image = capture_image(
                    camera,
                    camera_connection,
                )

                process_with_tesseract_big_output(image)

            elif choice == "3":
                print("\nCapturing image...")

                image = capture_image(
                    camera,
                    camera_connection,
                )

                process_with_trocr(image)

            elif choice == "4":
                print("\nLoading sample...")

                image = cv2.imread("output_image/history/2026-11-05_12-31-56.jpg")

                if image is None:
                    print("Could not load image.")
                    continue

                process_with_tesseract_big_output(image)

            elif choice == "5":
                print("Testing Arduino control...")

                while True:
                    compartment = input("Compartment (q to quit): ").strip()

                    if compartment.lower() == "q":
                        break

                    ArduinoControl.i_like_to_move_it_move_it(
                        arduino_connection,
                        compartment,
                    )

            elif choice == "q":
                print("Exiting...")

                if arduino_connection:
                    arduino_connection.disconnect()

                if camera_connection:
                    camera_connection.disconnect()

                break

            else:
                print("Invalid option.")

        except Exception as e:
            print(f"\nError: {e}\n")


def main():
    print("\nStarting process...\n")
    pre_menu()


def retake_and_process(camera, camera_connection):
    image = capture_image(
        camera,
        camera_connection,
    )

    text = process_with_tesseract(image)
    return text


if __name__ == "__main__":
    main()
