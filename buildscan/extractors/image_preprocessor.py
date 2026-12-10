"""Image preprocessing for better OCR results on construction drawings."""
import logging
import cv2
import numpy as np
from PIL import Image

logger = logging.getLogger(__name__)


def preprocess_for_ocr(image: Image.Image) -> Image.Image:
    """Preprocess an image for better OCR: grayscale, denoise, binarize."""
    img = np.array(image)

    # Convert to grayscale if color
    if len(img.shape) == 3:
        gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    else:
        gray = img

    # Denoise
    denoised = cv2.fastNlMeansDenoising(gray, h=10)

    # Adaptive threshold (good for drawings with varying background)
    binary = cv2.adaptiveThreshold(
        denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 15, 8
    )

    return Image.fromarray(binary)


def deskew(image: Image.Image, max_angle: float = 5.0) -> Image.Image:
    """Correct small rotation in scanned drawings."""
    img = np.array(image.convert("L"))
    # Detect edges
    edges = cv2.Canny(img, 50, 150, apertureSize=3)
    # Detect lines via Hough transform
    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=100, minLineLength=100, maxLineGap=10)

    if lines is None:
        return image

    # Calculate median angle of detected lines
    angles = []
    for line in lines:
        x1, y1, x2, y2 = line[0]
        angle = np.degrees(np.arctan2(y2 - y1, x2 - x1))
        if abs(angle) < max_angle:
            angles.append(angle)

    if not angles:
        return image

    median_angle = np.median(angles)
    if abs(median_angle) < 0.1:
        return image

    logger.info(f"Deskewing by {median_angle:.2f}°")
    (h, w) = img.shape
    center = (w // 2, h // 2)
    M = cv2.getRotationMatrix2D(center, median_angle, 1.0)
    rotated = cv2.warpAffine(np.array(image), M, (w, h), flags=cv2.INTER_LINEAR, borderValue=(255, 255, 255))
    return Image.fromarray(rotated)


def enhance_contrast(image: Image.Image) -> Image.Image:
    """Enhance contrast using CLAHE for faded drawings."""
    img = np.array(image.convert("L"))
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(img)
    return Image.fromarray(enhanced)
