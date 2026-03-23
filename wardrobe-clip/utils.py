"""
File validation, image resize, and wardrobe filtering helpers.
"""
from __future__ import annotations

import base64
import io
from typing import Any, Dict, List, Optional

from PIL import Image

from constants import ACCEPTED_IMAGE_TYPES, IMAGE_SIZE, MAX_FILE_SIZE_MB


def validate_file(
    filename: str,
    size_bytes: int,
    content_type: Optional[str] = None,
) -> tuple[bool, str]:
    """
    Validate upload: extension, size <= MAX_FILE_SIZE_MB.
    Returns (ok, error_message).
    """
    if not filename:
        return False, "No filename"
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ACCEPTED_IMAGE_TYPES:
        return False, f"Invalid type .{ext}. Allowed: {', '.join(ACCEPTED_IMAGE_TYPES)}"
    max_b = MAX_FILE_SIZE_MB * 1024 * 1024
    if size_bytes > max_b:
        return False, f"File too large (max {MAX_FILE_SIZE_MB} MB)"
    return True, ""


def resize_image(image: Image.Image) -> bytes:
    """Resize to IMAGE_SIZE and return JPEG bytes."""
    rgb = image.convert("RGB").resize(IMAGE_SIZE, Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    rgb.save(buf, format="JPEG", quality=88)
    return buf.getvalue()


def image_to_b64(jpeg_bytes: bytes) -> str:
    """Encode JPEG bytes as base64 string."""
    return base64.b64encode(jpeg_bytes).decode("ascii")


def b64_to_image(b64: str) -> Image.Image:
    """Decode base64 JPEG to PIL Image."""
    raw = base64.b64decode(b64)
    return Image.open(io.BytesIO(raw)).convert("RGB")


def filter_wardrobe(
    items: List[Dict[str, Any]],
    category: Optional[str] = None,
    search_query: str = "",
) -> List[Dict[str, Any]]:
    """
    Filter by category (exact match on item['category']) and search string
    (case-insensitive match on name, tags, color, category).
    """
    out = items
    if category and category != "All":
        out = [i for i in out if i.get("category") == category]
    q = search_query.strip().lower()
    if not q:
        return out

    def matches(item: Dict[str, Any]) -> bool:
        fields = [
            str(item.get("name", "")),
            str(item.get("category", "")),
            str(item.get("color", "")),
        ]
        tags = item.get("tags") or []
        fields.extend(str(t).lower() for t in tags)
        blob = " ".join(fields).lower()
        return q in blob

    return [i for i in out if matches(i)]


def count_by_category(items: List[Dict[str, Any]]) -> Dict[str, int]:
    """Count items per category key."""
    counts: Dict[str, int] = {}
    for i in items:
        c = i.get("category", "Unknown")
        counts[c] = counts.get(c, 0) + 1
    return counts
