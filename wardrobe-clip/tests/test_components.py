"""HTML component tests."""
from __future__ import annotations

import pytest

from components import (
    inspiration_card_html,
    outfit_card_html,
    product_card_html,
    tag_badge_html,
    wardrobe_card_html,
)


def test_tag_badge_span() -> None:
    h = tag_badge_html("test")
    assert "<span" in h and "test" in h
    h_light = tag_badge_html("x", theme="light")
    assert "x" in h_light


def test_wardrobe_card_contains_name_category() -> None:
    item = {
        "name": "White Tee",
        "category": "Tops",
        "image_b64": "abc",
    }
    h = wardrobe_card_html(item, 88.0, "id-1")
    assert "White Tee" in h
    assert "Tops" in h
    assert "88%" in h


def test_outfit_card_name() -> None:
    h = outfit_card_html({"outfitName": "Cool Fit", "description": "Nice", "stylingTips": ["a"]}, [])
    assert "Cool Fit" in h


def test_product_card_fields() -> None:
    h = product_card_html({"name": "N", "brand": "B", "price": "$10"})
    assert "N" in h and "B" in h and "$10" in h


def test_inspiration_heart_saved() -> None:
    h1 = inspiration_card_html({"title": "T", "url": "https://example.com/x.jpg"}, saved=True)
    h2 = inspiration_card_html({"title": "T", "url": "https://example.com/x.jpg"}, saved=False)
    assert "♥" in h1
    assert "♡" in h2
