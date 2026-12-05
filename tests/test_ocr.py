from io import BytesIO
import shutil
import pytest
from PIL import Image, ImageDraw, ImageFont
from verifyonce_automation.ocr import extract_document_text, OCRProcessingError


def build_sample_image():
    image = Image.new("RGB", (1500, 500), "white")
    draw = ImageDraw.Draw(image)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 48)
    except OSError:
        font = ImageFont.load_default()
    for index, line in enumerate([
        "VERIFYONCE - FICTIONAL SAMPLE",
        "Name: Rahul Sharma",
        "Age: 22",
        "State: Delhi",
    ]):
        draw.text((40, 30 + index * 110), line, fill="black", font=font)
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer


@pytest.mark.skipif(shutil.which("tesseract") is None, reason="Tesseract executable is not installed")
def test_clear_sample_image_returns_non_empty_text():
    result = extract_document_text(build_sample_image())
    assert "Rahul Sharma" in result["text"]
    assert result["engine"] == "tesseract"
    assert any("not proof" in warning for warning in result["warnings"])


def test_unreadable_file_raises_clean_value_error():
    with pytest.raises(ValueError, match="Unsupported or unreadable image"):
        extract_document_text(BytesIO(b"not an image"))


def test_missing_input_raises_clean_value_error():
    with pytest.raises(ValueError, match="No image"):
        extract_document_text(None)


def test_pil_image_input_is_supported():
    image = Image.new("RGB", (20, 20), "white")
    try:
        if shutil.which("tesseract"):
            result = extract_document_text(image)
            assert result["engine"] == "tesseract"
    finally:
        image.close()
