"""
CLIP (ViT-B/32) image understanding — category, colour, style, season.
Model is loaded once via Streamlit cache when running the app; tests use mocks/stubs.
"""
from __future__ import annotations

import io
from typing import List, Tuple

import streamlit as st
import torch
from PIL import Image

from constants import (
    CATEGORY_MAP,
    CLIP_CATEGORY_LABELS,
    CLIP_COLOUR_LABELS,
    CLIP_MODEL_NAME,
    CLIP_SEASON_LABELS,
    CLIP_SEASON_PROMPTS,
    CLIP_STYLE_LABELS,
    IMAGE_SIZE,
)


def _clip_prompt(label: str) -> str:
    """Format a CLIP text prompt for category-style classification."""
    return f"a photo of a {label}"


@st.cache_resource(show_spinner="Loading CLIP model…")
def _load_clip() -> tuple[torch.nn.Module, callable, torch.device]:
    """
    Load CLIP ViT-B/32 once. CPU only.
    First download is ~350 MB.
    """
    import clip  # type: ignore[import-untyped]

    device = torch.device("cpu")
    model, preprocess = clip.load(CLIP_MODEL_NAME, device=device, download_root=None)
    model.eval()
    return model, preprocess, device


def get_clip_model() -> tuple[torch.nn.Module, callable, torch.device]:
    """Return cached CLIP model, preprocess, and device."""
    return _load_clip()


def _encode_image(
    model: torch.nn.Module,
    preprocess: callable,
    device: torch.device,
    image: Image.Image,
) -> torch.Tensor:
    """Preprocess and encode a PIL image with CLIP."""
    img = image.convert("RGB").resize(IMAGE_SIZE)
    tensor = preprocess(img).unsqueeze(0).to(device)
    with torch.no_grad():
        feats = model.encode_image(tensor)
    feats = feats / feats.norm(dim=-1, keepdim=True)
    return feats


def _encode_texts(
    model: torch.nn.Module,
    device: torch.device,
    prompts: List[str],
) -> torch.Tensor:
    """Tokenize and encode text prompts."""
    import clip  # type: ignore[import-untyped]

    tokens = clip.tokenize(prompts).to(device)
    with torch.no_grad():
        t = model.encode_text(tokens)
    t = t / t.norm(dim=-1, keepdim=True)
    return t


def _softmax_probs(image_feats: torch.Tensor, text_feats: torch.Tensor) -> torch.Tensor:
    """Cosine similarity scaled as CLIP logits -> softmax probabilities."""
    logit_scale = 100.0
    logits = logit_scale * image_feats @ text_feats.T
    return logits.softmax(dim=-1).squeeze(0)


def classify_category(image: Image.Image) -> str:
    """
    Classify clothing category using CLIP against candidate garment labels.
    Returns the raw label key (e.g. 't-shirt', 'jeans').
    """
    model, preprocess, device = get_clip_model()
    prompts = [_clip_prompt(lbl) for lbl in CLIP_CATEGORY_LABELS]
    img_f = _encode_image(model, preprocess, device, image)
    txt_f = _encode_texts(model, device, prompts)
    probs = _softmax_probs(img_f, txt_f)
    idx = int(probs.argmax().item())
    raw = CLIP_CATEGORY_LABELS[idx]
    # Low-confidence fallback: default to a generic top
    if float(probs[idx].item()) < 0.02:
        return "t-shirt"
    return raw


def classify_colour(image: Image.Image) -> tuple[str, list[str]]:
    """
    Return (primary_colour, all_detected_colours) using CLIP over colour prompts.
    Secondary colours: labels with prob > 0.15 of primary.
    """
    model, preprocess, device = get_clip_model()
    prompts = [f"a garment that is primarily {c} coloured" for c in CLIP_COLOUR_LABELS]
    img_f = _encode_image(model, preprocess, device, image)
    txt_f = _encode_texts(model, device, prompts)
    probs = _softmax_probs(img_f, txt_f)
    sorted_idx = probs.argsort(descending=True)
    primary = CLIP_COLOUR_LABELS[int(sorted_idx[0].item())]
    threshold = max(0.12, float(probs[sorted_idx[0]].item() * 0.35))
    all_c: List[str] = []
    for i in sorted_idx.tolist():
        if float(probs[i].item()) >= threshold:
            all_c.append(CLIP_COLOUR_LABELS[int(i)])
    if primary not in all_c:
        all_c.insert(0, primary)
    return primary, all_c[:5]


def classify_style(image: Image.Image) -> list[str]:
    """Return up to 3 style tags ranked by CLIP probability."""
    model, preprocess, device = get_clip_model()
    prompts = [f"a {s} fashion outfit garment" for s in CLIP_STYLE_LABELS]
    img_f = _encode_image(model, preprocess, device, image)
    txt_f = _encode_texts(model, device, prompts)
    probs = _softmax_probs(img_f, txt_f)
    top3 = probs.topk(min(3, len(CLIP_STYLE_LABELS)))
    return [CLIP_STYLE_LABELS[int(i)] for i in top3.indices.tolist()]


def classify_season(image: Image.Image) -> list[str]:
    """
    Infer suitable seasons from CLIP using season names + fabric-weight cues.
    """
    model, preprocess, device = get_clip_model()
    season_prompts = [f"a garment suitable for {s}" for s in CLIP_SEASON_LABELS]
    cue_prompts = CLIP_SEASON_PROMPTS
    all_prompts = season_prompts + cue_prompts
    img_f = _encode_image(model, preprocess, device, image)
    txt_f = _encode_texts(model, device, all_prompts)
    probs = _softmax_probs(img_f, txt_f)
    # First 5 indices map to CLIP_SEASON_LABELS
    season_probs = probs[: len(CLIP_SEASON_LABELS)]
    top = season_probs.topk(2)
    out: List[str] = [CLIP_SEASON_LABELS[int(i)] for i in top.indices.tolist()]
    if "All Season" not in out and float(season_probs.max().item()) < 0.18:
        out.append("All Season")
    return list(dict.fromkeys(out))[:4]


def analyse_clothing_item(image_bytes: bytes, media_type: str) -> dict:
    """
    Full CLIP pipeline for one upload.

    Returns dict with name, category, color, colors, style, season, description,
    tags, clip_confidence.
    """
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    raw_category = classify_category(image)
    primary, colors = classify_colour(image)
    styles = classify_style(image)
    seasons = classify_season(image)

    app_category = CATEGORY_MAP.get(raw_category, "Tops")
    name = f"{primary.title()} {raw_category.replace('-', ' ').title()}".strip()
    top_style = styles[0] if styles else "casual"
    description = (
        f"A {primary} {raw_category} in {app_category.lower()} style, "
        f"leaning {top_style}, suitable for {', '.join(seasons)}."
    )
    tags = [raw_category, primary, top_style]

    model, preprocess, device = get_clip_model()
    prompts = [_clip_prompt(lbl) for lbl in CLIP_CATEGORY_LABELS]
    img_f = _encode_image(model, preprocess, device, image)
    txt_f = _encode_texts(model, device, prompts)
    probs = _softmax_probs(img_f, txt_f)
    clip_confidence = float(probs.max().item())

    return {
        "name": name,
        "category": app_category,
        "color": primary,
        "colors": colors,
        "style": styles,
        "season": seasons,
        "description": description,
        "tags": tags,
        "clip_confidence": clip_confidence,
        "media_type": media_type,
        "_raw_category": raw_category,
    }
