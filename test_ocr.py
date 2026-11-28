from PIL import Image, ImageDraw
from services.ocr_service import extract_text


def main():
    image = Image.new("RGB", (1200, 420), "white")
    draw = ImageDraw.Draw(image)
    draw.text((60, 50), "VERIFYONCE - SAMPLE DOCUMENT", fill="black")
    draw.text((60, 140), "Name: Rahul Sharma", fill="black")
    draw.text((60, 210), "Document Type: Sample Identity", fill="black")
    draw.text((60, 280), "City: New Delhi", fill="black")

    sample_path = "sample_document.png"
    image.save(sample_path)

    with open(sample_path, "rb") as sample_file:
        extracted = extract_text(sample_file)

    print("\\n--- OCR RESULT ---")
    print(extracted)
    print(f"\\nSample image saved as: {sample_path}")


if __name__ == "__main__":
    main()
