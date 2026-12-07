import subprocess
from pathlib import Path

import cv2

from electric.arduino_control import ArduinoControl
from electric.camera_control import CameraControl
from electric.electronic_connection import ElectronicConnections
from image_processing.picture_processor import PictureProcessor
from ocr.tesseract import Tesseract
from result_processing.result_processor import ResultProcessor


def capture_image(camera, camera_connection):
    image = camera.take_picture(camera_connection)

    if image is None:
        raise RuntimeError("Failed to capture image")

    return image


def process_with_tesseract(image):

    PictureProcessor.save_debug(
        image,
        "tesseract_debug.png",
    )

    print("Extracting Text...")

    text, confidence, word_data = Tesseract.image_to_text_with_confidence(image)

    print("Handing it to Result Matching")

    return text


def process_with_tesseract_big_output(image):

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

    PictureProcessor.save_debug(
        image,
        "trocr_debug.png",
    )

    text = TrOCR.image_to_text(image)
    return text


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
        print("4 - Text contours")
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

            elif choice == "4":
                envelope = PictureProcessor.crop_to_envelope(
                    # "test_images/10 random aresses PNG/page-6.png"
                    # "test_images/handwriting_sample.jpg"
                    "test_images/generated_pi_address.png"
                )
                mask = PictureProcessor.create_text_mask(envelope)
                contours = PictureProcessor.find_text_contours(mask)
                crops = PictureProcessor.crop_contours(envelope, contours)
                texts = []
                print()
                for crop in crops:
                    texts.append(process_with_trocr(crop))
                ResultProcessor().process_multiple_strings(texts)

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
        print()

        print("-- Electronics Debugging --")
        print("4 - Test Arduino control")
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

                    image = capture_image(
                        camera,
                        camera_connection,
                    )
                    mask = PictureProcessor.create_text_mask(image)
                    contours = PictureProcessor.find_text_contours(mask)
                    crops = PictureProcessor.crop_contours(image, contours)
                    texts = []
                    print()
                    for crop in crops:
                        texts.append(process_with_trocr(crop))
                    ResultProcessor().process_multiple_strings(texts)
                    text = process_with_trocr(image)

                    compartment = ResultProcessor().process_multiple_strings(text)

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
                print("Testing Arduino control...")

                while arduino_connection.health_check():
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


if __name__ == "__main__":
    main()
