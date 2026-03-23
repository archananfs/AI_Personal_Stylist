"""Utils tests."""
from __future__ import annotations

import io

import pytest
from PIL import Image

import utils


def test_validate_accepts_png() -> None:
    ok, msg = utils.validate_file("a.png", 1000)
    assert ok and msg == ""


def test_validate_rejects_pdf() -> None:
    ok, msg = utils.validate_file("x.pdf", 100)
    assert not ok


def test_validate_rejects_huge() -> None:
    ok, msg = utils.validate_file("h.jpg", 20 * 1024 * 1024)
    assert not ok


def test_resize_224_jpeg() -> None:
    im = Image.new("RGB", (500, 300), color="red")
    out = utils.resize_image(im)
    assert isinstance(out, bytes)
    im2 = Image.open(io.BytesIO(out))
    assert im2.size == (224, 224)


def test_filter_category() -> None:
    items = [
        {"name": "a", "category": "Tops", "color": "red", "tags": []},
        {"name": "b", "category": "Shoes", "color": "black", "tags": []},
    ]
    assert len(utils.filter_wardrobe(items, "Tops", "")) == 1


def test_filter_search_case_insensitive() -> None:
    items = [{"name": "Blue Jeans", "category": "Bottoms", "color": "blue", "tags": ["denim"]}]
    assert len(utils.filter_wardrobe(items, None, "BLUE")) == 1
    assert len(utils.filter_wardrobe(items, None, "jeans")) == 1


def test_count_by_category() -> None:
    items = [
        {"category": "Tops"},
        {"category": "Tops"},
        {"category": "Shoes"},
    ]
    c = utils.count_by_category(items)
    assert c["Tops"] == 2
    assert c["Shoes"] == 1
