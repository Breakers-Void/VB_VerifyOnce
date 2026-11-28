import os

import pytesseract
from PIL import Image, ImageOps, ImageFilter


# TESSERACT_CMD can override this path on another machine or deployment host.
pytesseract.pytesseract.tesseract_cmd = os.getenv(
    "TESSERACT_CMD",
    r"C:\Program Files\Tesseract-OCR\tesseract.exe",
)


def extract_text(image_file):
    """Extract English text from an image file-like object or image path."""
    if image_file is None:
        raise ValueError("No image was provided.")

    try:
        with Image.open(image_file) as source:
            image = ImageOps.exif_transpose(source)
            image = image.convert("RGB")
            image = ImageOps.grayscale(image)
            image = ImageOps.autocontrast(image)
            image = image.filter(ImageFilter.SHARPEN)

            return pytesseract.image_to_string(image, lang="eng").strip()

    except pytesseract.TesseractNotFoundError as error:
        raise RuntimeError(
            "Tesseract OCR executable was not found. Install Tesseract and "
            "set TESSERACT_CMD to its executable path."
        ) from error
    except Exception as error:
        raise RuntimeError(f"OCR processing failed: {error}") from error
