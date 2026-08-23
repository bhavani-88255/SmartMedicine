"""
M2 - OCR Module
ocr_extract.py

Uses Tesseract OCR (with optional EasyOCR fallback) to extract the medicine
name and printed text from the preprocessed tablet strip image.
"""

import platform
import os
import pytesseract
from PIL import Image

# On Windows, pytesseract cannot find the Tesseract engine automatically.
# If you installed Tesseract at the default location, this line points to it.
# (No effect on Mac/Linux, or if you installed Tesseract elsewhere / added it to PATH.)
if platform.system() == "Windows":
    default_path = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    if os.path.exists(default_path):
        pytesseract.pytesseract.tesseract_cmd = default_path


def extract_text_tesseract(image_path):
    """Extract raw text from an image using Tesseract OCR."""
    img = Image.open(image_path)
    text = pytesseract.image_to_string(img)
    return text.strip()


def extract_text_easyocr(image_path):
    """
    Optional fallback using EasyOCR (heavier, but sometimes more accurate on
    photographed tablet strips). Only used if Tesseract gives poor results.
    """
    try:
        import easyocr
    except ImportError:
        return ""

    reader = easyocr.Reader(["en"], gpu=False)
    results = reader.readtext(image_path, detail=0)
    return " ".join(results).strip()


def extract_medicine_text(image_path):
    """
    Main entry point for OCR extraction. Tries Tesseract first; if the
    result is very short/empty, falls back to EasyOCR when available.
    """
    text = extract_text_tesseract(image_path)

    if len(text) < 3:
        fallback = extract_text_easyocr(image_path)
        if fallback:
            text = fallback

    return text


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python ocr_extract.py <image_path>")
    else:
        print(extract_medicine_text(sys.argv[1]))
