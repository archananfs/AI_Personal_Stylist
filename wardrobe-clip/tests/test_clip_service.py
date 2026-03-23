"""Tests for CLIP service (mocked — no GPU)."""
from __future__ import annotations

import io
from unittest.mock import MagicMock, patch

import pytest
from PIL import Image


class _FakeProbs:
    """Mimics torch tensor slice used by clip_service."""

    def __init__(self, scores: list[float]) -> None:
        self._scores = scores

    def softmax(self, dim: int = -1) -> _FakeProbs:
        return self

    def squeeze(self, dim: int = 0) -> _FakeProbs:
        return self

    def argmax(self) -> "_FakeIdx":
        m = max(range(len(self._scores)), key=lambda i: self._scores[i])
        return _FakeIdx(m)

    def __getitem__(self, i: object) -> "_FakeVal":
        if isinstance(i, _FakeIdx):
            idx = int(i.item())
        else:
            idx = int(i)  # type: ignore[arg-type]
        return _FakeVal(float(self._scores[idx]))

    def max(self) -> "_FakeVal":
        return _FakeVal(max(self._scores))

    def topk(self, k: int) -> "_FakeTop":
        idx = sorted(range(len(self._scores)), key=lambda i: -self._scores[i])[:k]
        return _FakeTop(idx)

    def argsort(self, descending: bool = False) -> "_FakeIdxList":
        order = sorted(range(len(self._scores)), key=lambda i: self._scores[i], reverse=descending)
        return _FakeIdxList(order)


class _FakeIdx:
    def __init__(self, v: int) -> None:
        self._v = v

    def item(self) -> int:
        return self._v


class _FakeVal:
    def __init__(self, v: float) -> None:
        self._v = v

    def item(self) -> float:
        return self._v


class _FakeTop:
    def __init__(self, indices: list[int]) -> None:
        self.indices = _FakeIdxList(indices)


class _FakeIdxList:
    def __init__(self, idx: list[int]) -> None:
        self._idx = idx

    def tolist(self) -> list[int]:
        return list(self._idx)

    def __getitem__(self, i: int) -> _FakeIdx:
        return _FakeIdx(self._idx[i])


def test_clip_prompt_format() -> None:
    """CLIP category prompts use 'a photo of a {label}'."""
    from clip_service import _clip_prompt

    assert _clip_prompt("t-shirt") == "a photo of a t-shirt"


def test_category_mapping() -> None:
    """Raw labels map to app categories."""
    from constants import CATEGORY_MAP

    assert CATEGORY_MAP["t-shirt"] == "Tops"
    assert CATEGORY_MAP["jeans"] == "Bottoms"
    assert CATEGORY_MAP["dress"] == "Dresses"
    assert CATEGORY_MAP["jacket"] == "Outerwear"
    assert CATEGORY_MAP["sneakers"] == "Shoes"
    assert CATEGORY_MAP["handbag"] == "Bags"
    assert CATEGORY_MAP["belt"] == "Accessories"


def test_classify_category_returns_string_from_list() -> None:
    """classify_category returns a string from candidate list."""
    scores = [1.0] + [0.0] * 26
    with patch("clip_service.get_clip_model", return_value=(MagicMock(), MagicMock(), "cpu")):
        with patch("clip_service._encode_image", return_value=MagicMock()):
            with patch("clip_service._encode_texts", return_value=MagicMock()):
                with patch("clip_service._softmax_probs", return_value=_FakeProbs(scores)):
                    from clip_service import classify_category

                    out = classify_category(Image.new("RGB", (64, 64)))
                    assert isinstance(out, str)
                    assert len(out) > 0


def test_classify_colour_returns_tuple() -> None:
    """classify_colour returns (str, list)."""
    scores = [0.9, 0.2] + [0.01] * 17  # 19 colours
    with patch("clip_service.get_clip_model", return_value=(MagicMock(), MagicMock(), "cpu")):
        with patch("clip_service._encode_image", return_value=MagicMock()):
            with patch("clip_service._encode_texts", return_value=MagicMock()):
                with patch("clip_service._softmax_probs", return_value=_FakeProbs(scores)):
                    from clip_service import classify_colour

                    primary, all_c = classify_colour(Image.new("RGB", (64, 64)))
                    assert isinstance(primary, str)
                    assert isinstance(all_c, list)


def test_analyse_clothing_item_structure() -> None:
    """analyse_clothing_item returns dict with required keys and confidence in [0,1]."""
    img = Image.new("RGB", (224, 224), color=(200, 200, 200))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    data = buf.getvalue()

    cat_scores = [0.0] * 27
    cat_scores[5] = 0.95

    with patch("clip_service.classify_category", return_value="shirt"):
        with patch("clip_service.classify_colour", return_value=("white", ["white"])):
            with patch("clip_service.classify_style", return_value=["casual"]):
                with patch("clip_service.classify_season", return_value=["All Season"]):
                    with patch("clip_service.get_clip_model", return_value=(MagicMock(), MagicMock(), "cpu")):
                        with patch("clip_service._encode_image", return_value=MagicMock()):
                            with patch("clip_service._encode_texts", return_value=MagicMock()):
                                with patch(
                                    "clip_service._softmax_probs",
                                    return_value=_FakeProbs(cat_scores),
                                ):
                                    from clip_service import analyse_clothing_item

                                    d = analyse_clothing_item(data, "image/jpeg")
    assert "name" in d
    assert "category" in d
    assert "color" in d
    assert "colors" in d
    assert "style" in d
    assert "season" in d
    assert "description" in d
    assert "tags" in d
    assert "clip_confidence" in d
    assert isinstance(d["clip_confidence"], float)
    assert 0 <= d["clip_confidence"] <= 1
    assert d["category"] == "Tops"


def test_low_confidence_fallback_category() -> None:
    """Very low probability falls back to t-shirt in classify_category."""
    scores = [0.001] * 27
    with patch("clip_service.get_clip_model", return_value=(MagicMock(), MagicMock(), "cpu")):
        with patch("clip_service._encode_image", return_value=MagicMock()):
            with patch("clip_service._encode_texts", return_value=MagicMock()):
                with patch("clip_service._softmax_probs", return_value=_FakeProbs(scores)):
                    from clip_service import classify_category

                    assert classify_category(Image.new("RGB", (32, 32))) == "t-shirt"
