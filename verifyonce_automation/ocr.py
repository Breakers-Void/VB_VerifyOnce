"""Local Tesseract OCR adapter. OCR is extraction, never authenticity verification."""
from __future__ import annotations

import os
from pathlib import Path
from typing import BinaryIO

import pytesseract
from PIL import Image, ImageFilter, ImageOps, UnidentifiedImageError

SUPPORTED_IMAGE_FORMATS = {"PNG", "JPEG", "TIFF", "BMP", "WEBP"}


class OCRProcessingError(RuntimeError):
    """Raised when the OCR engine is unavailable or fails during processing."""


def _open_image(file_or_image):
    if file_or_image is None:
        raise ValueError("No image was provided.")
    if isinstance(file_or_image, Image.Image):
        return file_or_image.copy()
    try:
        image = Image.open(file_or_image)
        image.load()
        return image
    except (UnidentifiedImageError, OSError, ValueError, TypeError) as exc:
        raise ValueError(
            "Unsupported or unreadable image. Supported formats: PNG, JPEG, TIFF, BMP and WEBP."
        ) from exc


def extract_document_text(file_or_image) -> dict:
    """OCR an image and return JSON-serializable text and metadata.

    Accepts a filesystem path, file-like binary object, or PIL Image.
    """
    image = _open_image(file_or_image)
    try:
        image_format = (image.format or "").upper()
        if image_format and image_format not in SUPPORTED_IMAGE_FORMATS:
            raise ValueError(f"Unsupported image format: {image_format}")
        prepared = ImageOps.exif_transpose(image).convert("RGB")
        prepared = ImageOps.autocontrast(ImageOps.grayscale(prepared)).filter(ImageFilter.SHARPEN)

        configured_cmd = os.getenv("TESSERACT_CMD")
        if configured_cmd:
            pytesseract.pytesseract.tesseract_cmd = configured_cmd
        try:
            text = pytesseract.image_to_string(prepared, lang="eng").strip()
        except pytesseract.TesseractNotFoundError as exc:
            raise OCRProcessingError(
                "Tesseract executable was not found. Install Tesseract and optionally set TESSERACT_CMD."
            ) from exc
        except pytesseract.TesseractError as exc:
            raise OCRProcessingError(f"Tesseract OCR failed: {exc}") from exc
        warnings = [
            "OCR output is unverified candidate text and is not proof of document authenticity."
        ]
        if not text:
            warnings.append("No readable text was detected in the image.")
        return {
            "text": text,
            "engine": "tesseract",
            "language": "eng",
            "image_format": image_format or None,
            "warnings": warnings,
        }
    finally:
        image.close()


def extract_text(file_or_image) -> str:
    """Backward-compatible convenience function returning OCR text only."""
    return extract_document_text(file_or_image)["text"]
