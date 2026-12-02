"""Security utilities: sanitization, upload validation, and basic content moderation."""

from __future__ import annotations

import hashlib
import html
import io
import re
from typing import Tuple

from PIL import Image, UnidentifiedImageError

ALLOWED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
ALLOWED_MIME_TYPES = {"image/png", "image/jpeg", "image/webp"}

# Mild keyword moderation guard for public gallery submissions
BLOCKED_MODERATION_TERMS = {
    "porn", "nsfw", "nude", "hate speech", "kill yourself", "terrorist",
    "scam", "phishing", "malware", "explicit violence",
}


def sanitize_text(value: str, max_length: int = 2000) -> str:
    """Trim, normalize whitespace, escape HTML tags, and enforce length."""
    if value is None:
        return ""
    cleaned = str(value).strip()
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", cleaned)
    cleaned = html.escape(cleaned, quote=False)
    if len(cleaned) > max_length:
        cleaned = cleaned[:max_length]
    return cleaned


def sanitize_list(values: list[str], max_items: int = 12, max_item_length: int = 120) -> list[str]:
    result = []
    for item in values[:max_items]:
        s = sanitize_text(item, max_length=max_item_length)
        if s:
            result.append(s)
    return result


def sanitize_svg(svg_content: str) -> str:
    """Strip potentially dangerous SVG script/event handlers."""
    if not svg_content:
        return ""
    cleaned = re.sub(r"<script[\s\S]*?</script>", "", svg_content, flags=re.IGNORECASE)
    cleaned = re.sub(r"\son\w+\s*=\s*(['\"]).*?\1", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"javascript:", "", cleaned, flags=re.IGNORECASE)
    return cleaned.strip()


def validate_image_bytes(raw_bytes: bytes, max_bytes: int, declared_content_type: str, filename: str) -> Tuple[str, int, int, str]:
    """
    Validate uploaded image by size, extension, magic bytes, and Pillow decoding.
    Returns (canonical_mime, width, height, sha256_hex).
    """
    if not raw_bytes:
        raise ValueError("Uploaded file is empty.")
    if len(raw_bytes) > max_bytes:
        raise ValueError(f"File exceeds maximum allowed size of {max_bytes // (1024 * 1024)} MB.")

    lower_name = (filename or "").lower()
    if not any(lower_name.endswith(ext) for ext in ALLOWED_IMAGE_EXTENSIONS):
        raise ValueError("Unsupported file extension. Only PNG, JPG, JPEG, and WEBP are allowed.")

    if declared_content_type and declared_content_type.lower() not in ALLOWED_MIME_TYPES:
        raise ValueError("Unsupported file MIME type. Only PNG, JPEG, and WEBP images are allowed.")

    # Verify actual image signature & decode safely with Pillow
    try:
        img = Image.open(io.BytesIO(raw_bytes))
        img.verify()
        img2 = Image.open(io.BytesIO(raw_bytes))
        width, height = img2.size
        fmt = (img2.format or "").upper()
    except (UnidentifiedImageError, Exception) as exc:
        raise ValueError("File content is not a valid PNG, JPEG, or WEBP image.") from exc

    fmt_to_mime = {
        "PNG": "image/png",
        "JPEG": "image/jpeg",
        "WEBP": "image/webp",
    }
    if fmt not in fmt_to_mime:
        raise ValueError("Unsupported image format. Only PNG, JPEG, and WEBP are allowed.")

    if width < 16 or height < 16 or width > 8000 or height > 8000:
        raise ValueError("Image dimensions must be between 16x16 and 8000x8000 pixels.")

    digest = hashlib.sha256(raw_bytes).hexdigest()
    return fmt_to_mime[fmt], width, height, digest


def check_moderation(text: str) -> Tuple[bool, str]:
    """Check text against community moderation rules."""
    lower = (text or "").lower()
    for term in BLOCKED_MODERATION_TERMS:
        if term in lower:
            return False, f"Content flagged by community guidelines (disallowed term)."
    return True, ""
