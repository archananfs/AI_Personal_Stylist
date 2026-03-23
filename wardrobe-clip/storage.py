"""
JSON persistence for wardrobe items and saved outfits.
"""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from constants import DATA_DIR_NAME, OUTFITS_FILE, WARDROBE_FILE


def get_data_dir(base: Optional[Path] = None) -> Path:
    """Return the data directory path (created if missing)."""
    root = base or Path(__file__).resolve().parent
    d = root / DATA_DIR_NAME
    d.mkdir(parents=True, exist_ok=True)
    return d


def _wardrobe_path(base: Optional[Path] = None) -> Path:
    return get_data_dir(base) / WARDROBE_FILE


def _outfits_path(base: Optional[Path] = None) -> Path:
    return get_data_dir(base) / OUTFITS_FILE


def load_wardrobe(base: Optional[Path] = None) -> List[Dict[str, Any]]:
    """Load wardrobe items from JSON; corrupt or missing file -> []."""
    path = _wardrobe_path(base)
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            return []
        return data
    except (json.JSONDecodeError, OSError):
        return []


def save_wardrobe(items: List[Dict[str, Any]], base: Optional[Path] = None) -> None:
    """Write wardrobe list to JSON."""
    path = _wardrobe_path(base)
    path.write_text(json.dumps(items, indent=2), encoding="utf-8")


def add_wardrobe_item(item: Dict[str, Any], base: Optional[Path] = None) -> Dict[str, Any]:
    """Append one item with id and uploaded_at if missing."""
    items = load_wardrobe(base)
    if "id" not in item:
        item["id"] = str(uuid.uuid4())
    if "uploaded_at" not in item:
        item["uploaded_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    items.append(item)
    save_wardrobe(items, base)
    return item


def delete_wardrobe_item(item_id: str, base: Optional[Path] = None) -> bool:
    """Remove item by id. Returns True if removed."""
    items = load_wardrobe(base)
    new_items = [i for i in items if i.get("id") != item_id]
    if len(new_items) == len(items):
        return False
    save_wardrobe(new_items, base)
    return True


def clear_wardrobe(base: Optional[Path] = None) -> None:
    """Remove all wardrobe items (uploaded photos) from storage."""
    save_wardrobe([], base)


def load_outfits(base: Optional[Path] = None) -> List[Dict[str, Any]]:
    """Load saved outfits; corrupt or missing -> []."""
    path = _outfits_path(base)
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            return []
        return data
    except (json.JSONDecodeError, OSError):
        return []


def save_outfits(outfits: List[Dict[str, Any]], base: Optional[Path] = None) -> None:
    """Write outfits list to JSON."""
    path = _outfits_path(base)
    path.write_text(json.dumps(outfits, indent=2), encoding="utf-8")


def add_outfit(outfit: Dict[str, Any], base: Optional[Path] = None) -> Dict[str, Any]:
    """Prepend outfit (newest first) with id and saved_at."""
    outfits = load_outfits(base)
    if "id" not in outfit:
        outfit["id"] = str(uuid.uuid4())
    if "saved_at" not in outfit:
        outfit["saved_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    outfits.insert(0, outfit)
    save_outfits(outfits, base)
    return outfit


def delete_outfit(outfit_id: str, base: Optional[Path] = None) -> bool:
    """Remove outfit by id."""
    outfits = load_outfits(base)
    new_o = [o for o in outfits if o.get("id") != outfit_id]
    if len(new_o) == len(outfits):
        return False
    save_outfits(new_o, base)
    return True
