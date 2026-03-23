"""JSON storage tests."""
from __future__ import annotations

import json

import pytest

from constants import WARDROBE_FILE

import storage


def test_wardrobe_crud(tmp_path) -> None:
    base = tmp_path
    assert storage.load_wardrobe(base) == []
    item = {"name": "A", "category": "Tops", "image_b64": "x"}
    storage.add_wardrobe_item(item, base)
    items = storage.load_wardrobe(base)
    assert len(items) == 1
    assert items[0]["name"] == "A"
    assert "id" in items[0]
    ok = storage.delete_wardrobe_item(items[0]["id"], base)
    assert ok
    assert storage.load_wardrobe(base) == []


def test_outfits_newest_first(tmp_path) -> None:
    base = tmp_path
    storage.add_outfit({"outfitName": "First"}, base)
    storage.add_outfit({"outfitName": "Second"}, base)
    out = storage.load_outfits(base)
    assert out[0]["outfitName"] == "Second"
    assert out[1]["outfitName"] == "First"


def test_corrupt_json_empty(tmp_path) -> None:
    p = storage.get_data_dir(tmp_path) / WARDROBE_FILE
    p.write_text("{broken", encoding="utf-8")
    assert storage.load_wardrobe(tmp_path) == []


def test_outfit_delete(tmp_path) -> None:
    base = tmp_path
    o = storage.add_outfit({"outfitName": "X"}, base)
    assert storage.delete_outfit(o["id"], base)
    assert storage.load_outfits(base) == []


def test_clear_wardrobe(tmp_path) -> None:
    base = tmp_path
    storage.add_wardrobe_item({"name": "A", "category": "Tops", "image_b64": "x"}, base)
    storage.add_wardrobe_item({"name": "B", "category": "Shoes", "image_b64": "y"}, base)
    assert len(storage.load_wardrobe(base)) == 2
    storage.clear_wardrobe(base)
    assert storage.load_wardrobe(base) == []
