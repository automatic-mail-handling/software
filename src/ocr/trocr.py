import cv2
import numpy as np
from PIL import Image
from transformers import TrOCRProcessor, VisionEncoderDecoderModel
from transformers import logging
from image_processing.picture_processor import PictureProcessor


class TrOCR:
    logging.set_verbosity_error()
    processor = TrOCRProcessor.from_pretrained("microsoft/trocr-large-handwritten")
    model = VisionEncoderDecoderModel.from_pretrained(
        "microsoft/trocr-large-handwritten"
    )

    @staticmethod
    def image_to_text(image):

        if isinstance(image, np.ndarray):
            image = PictureProcessor.cv2_to_pil(image)

        image = image.convert("RGB")

        try:
            pixel_values = TrOCR.processor(
                images=image, return_tensors="pt"
            ).pixel_values

            generated_ids = TrOCR.model.generate(pixel_values, max_new_tokens=100)

            text = TrOCR.processor.batch_decode(
                generated_ids, skip_special_tokens=True
            )[0]

            print("RESULT:", repr(text))

            return text

        except Exception as e:
            print(f"TrOCR error: {e}")
            return None
