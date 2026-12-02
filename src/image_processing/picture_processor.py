import cv2
import numpy as np
from pathlib import Path
from imutils.perspective import four_point_transform
from PIL import Image, ImageOps


class PictureProcessor:
    @staticmethod
    def cv2_to_pil(image):
        return Image.fromarray(
            cv2.cvtColor(
                image,
                cv2.COLOR_BGR2RGB,
            )
        )

    @staticmethod
    def create_text_mask(envelope):
        gray = cv2.cvtColor(envelope, cv2.COLOR_BGR2GRAY)

        thresh = cv2.adaptiveThreshold(
            gray,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV,
            31,
            11,
        )

        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (120, 3))

        return cv2.morphologyEx(
            thresh,
            cv2.MORPH_DILATE,
            kernel,
        )

    @staticmethod
    def find_text_contours(mask):
        contours = cv2.findContours(
            mask,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE,
        )

        contours = contours[0] if len(contours) == 2 else contours[1]

        return sorted(contours, key=lambda c: cv2.boundingRect(c)[1])

    @staticmethod
    def is_valid_contour(contour, envelope):
        x, y, w, h = cv2.boundingRect(contour)

        if w < 80:
            return False

        if h < 15:
            return False

        if y < 10:
            return False

        if y + h > envelope.shape[0] - 10:
            return False

        return True

    @staticmethod
    def has_enough_text(crop):

        gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)

        thresh = cv2.adaptiveThreshold(
            gray,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV,
            31,
            11,
        )

        ink_pixels = cv2.countNonZero(thresh)

        total_pixels = thresh.shape[0] * thresh.shape[1]

        return ink_pixels / total_pixels > 0.01

    @staticmethod
    def crop_to_envelope(image_path):
        img = cv2.imread(image_path)

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        _, thresh = cv2.threshold(gray, 180, 255, cv2.THRESH_BINARY)

        contours, _ = cv2.findContours(
            thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        largest = max(contours, key=cv2.contourArea)

        x, y, w, h = cv2.boundingRect(largest)

        envelope = img[y : y + h, x : x + w]

        PictureProcessor.save_debug(envelope, "envelope.jpg")

        return envelope

    @staticmethod
    def crop_contours(envelope, contours):

        crops = []

        for contour in contours:
            if not PictureProcessor.is_valid_contour(
                contour,
                envelope,
            ):
                continue

            x, y, w, h = cv2.boundingRect(contour)

            padding = 10

            crop = envelope[
                max(0, y - padding) : min(envelope.shape[0], y + h + padding),
                max(0, x - padding) : min(envelope.shape[1], x + w + padding),
            ]

            if not PictureProcessor.has_enough_text(crop):
                continue

            crops.append(crop)

        return crops

    @staticmethod
    def save_debug(image, filename):

        path = Path("output_image") / filename
        path.parent.mkdir(parents=True, exist_ok=True)

        if isinstance(image, np.ndarray):
            if len(image.shape) == 2:
                Image.fromarray(image).save(path)
            else:
                PictureProcessor.cv2_to_pil(image).save(path)

        else:
            image.save(path)
