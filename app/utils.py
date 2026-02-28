"""
Shared utility functions.
"""

import re
from fastapi import UploadFile


ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}


def validate_image_type(file: UploadFile) -> str:
    """Validate uploaded image MIME type and return it."""
    content_type = file.content_type or ""
    if content_type not in ALLOWED_IMAGE_TYPES:
        raise ValueError(
            f"Unsupported image type: {content_type}. "
            f"Allowed: {', '.join(ALLOWED_IMAGE_TYPES)}"
        )
    return content_type


def sanitize_markdown(text: str) -> str:
    """Light cleanup: strip leading/trailing whitespace, normalize newlines."""
    text = text.strip()
    text = re.sub(r"\n{3,}", "\n\n", text)  # max 2 blank lines
    return text


def build_error_response(message: str) -> dict:
    """Return a structured error payload."""
    return {
        "intent": "error",
        "response": f"## ⚠️ Error\n\n{message}",
    }
