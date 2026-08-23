"""
M1 - Image Capture Module
capture_image.py

Handles the tablet strip photo (from camera/upload) and preprocesses it
(crop, denoise, enhance contrast) so the OCR module can read it accurately.
"""

import cv2
import numpy as np


def preprocess_image(image_path, save_path=None):
    """
    Load an image, clean it up for OCR:
    - convert to grayscale
    - remove noise
    - enhance contrast
    - threshold to make text stand out

    Returns the path to the processed image.
    """
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Could not read image at {image_path}")

    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Denoise
    denoised = cv2.fastNlMeansDenoising(gray, h=15)

    # Contrast enhancement (CLAHE - Contrast Limited Adaptive Histogram Equalization)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(denoised)

    # Adaptive threshold to make text crisp for OCR
    processed = cv2.adaptiveThreshold(
        enhanced, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        31, 11
    )

    out_path = save_path or image_path.rsplit(".", 1)[0] + "_processed.png"
    cv2.imwrite(out_path, processed)
    return out_path


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python capture_image.py <image_path>")
    else:
        result = preprocess_image(sys.argv[1])
        print(f"Processed image saved to: {result}")
