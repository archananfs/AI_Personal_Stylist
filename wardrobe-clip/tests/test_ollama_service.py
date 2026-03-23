"""Ollama service tests (mocked)."""
from __future__ import annotations

from unittest.mock import MagicMock, patch

from ollama_service import (
    check_ollama_available,
    enumerate_all_outfits,
    generate_multiple_outfits,
    generate_outfit,
    parse_json_from_response,
    _build_prompt,
    _rule_based_outfit,
)


def test_parse_json_strips_fences() -> None:
    text = '```json\n{"a": 1}\n```'
    out = parse_json_from_response(text)
    assert out == {"a": 1}


def test_parse_json_invalid() -> None:
    assert parse_json_from_response("not json {") is None
    assert parse_json_from_response("") is None


def test_generate_empty_wardrobe() -> None:
    assert generate_outfit([], "m", "o", "s") is None


def test_rule_based_three_categories() -> None:
    w = [
        {"name": "T1", "category": "Tops"},
        {"name": "B1", "category": "Bottoms"},
        {"name": "S1", "category": "Shoes"},
    ]
    out = _rule_based_outfit(w)
    assert out is not None
    assert set(out["itemIndices"]) == {1, 2, 3}


def test_rule_based_tops_only() -> None:
    w = [
        {"name": "A", "category": "Tops"},
        {"name": "B", "category": "Tops"},
    ]
    out = _rule_based_outfit(w)
    assert out is not None
    assert 1 in out["itemIndices"]


def test_prompt_includes_mood_occasion_season() -> None:
    w = [{"name": "X", "category": "Tops", "color": "black", "style": ["casual"]}]
    p = _build_prompt(w, "Minimalist", "Work", "Winter")
    assert "Minimalist" in p
    assert "Work" in p
    assert "Winter" in p
    assert "Wardrobe" in p
    assert "1." in p


def test_check_ollama_connection_refused() -> None:
    with patch("urllib.request.urlopen", side_effect=OSError("refused")):
        assert check_ollama_available() is False


def test_generate_with_ollama_json_response() -> None:
    """Patch Ollama client to return valid JSON."""
    w = [{"name": "Tee", "category": "Tops", "color": "white", "style": ["casual"]}]
    payload = (
        '{"outfitName":"Test","itemIndices":[1],"description":"One. Two.",'
        '"stylingTips":["a","b","c"],"moodboard":"x y z","colorStory":"cs","missingPiece":"mp"}'
    )
    mock_client = MagicMock()
    mock_client.chat.return_value = {"message": {"content": payload}}

    with patch("ollama_service.check_ollama_available", return_value=True):
        with patch("ollama_service._ollama_client", return_value=mock_client):
            out = generate_outfit(w, "Casual", "Party", "Summer")

    assert out is not None
    assert out.get("outfitName") == "Test"
    assert out.get("_source") == "ollama"


def test_enumerate_cartesian_top_bottom_shoe() -> None:
    w = [
        {"name": "T1", "category": "Tops"},
        {"name": "T2", "category": "Tops"},
        {"name": "B1", "category": "Bottoms"},
        {"name": "S1", "category": "Shoes"},
    ]
    out = enumerate_all_outfits(w, max_outfits=100)
    assert len(out) == 2  # 2 tops × 1 bottom × 1 shoe
    keys = {tuple(sorted(o["itemIndices"])) for o in out}
    assert keys == {(1, 3, 4), (2, 3, 4)}


def test_enumerate_empty() -> None:
    assert enumerate_all_outfits([]) == []


def test_generate_multiple_offline_caps_count() -> None:
    w = [
        {"name": "T1", "category": "Tops"},
        {"name": "T2", "category": "Tops"},
        {"name": "B1", "category": "Bottoms"},
        {"name": "S1", "category": "Shoes"},
    ]
    with patch("ollama_service.check_ollama_available", return_value=False):
        multi = generate_multiple_outfits(w, "m", "o", "s", count=2)
    assert len(multi) == 2
    assert all(m.get("_source") == "enumerate" for m in multi)
