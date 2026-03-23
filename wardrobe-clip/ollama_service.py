"""
Ollama LLM outfit generation with JSON parsing and rule-based fallback.
"""
from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional

from constants import (
    DEFAULT_MULTI_OUTFIT_COUNT,
    MAX_ENUMERATED_OUTFITS,
    MAX_MULTI_OUTFIT_COUNT,
    OLLAMA_BASE_URL,
    OLLAMA_MODEL,
)


def _ollama_client() -> Any:
    """Return configured Ollama client (patchable in tests)."""
    import ollama  # type: ignore[import-untyped]

    host = OLLAMA_BASE_URL.replace("http://", "").replace("https://", "").rstrip("/")
    if "/" in host:
        host = host.split("/")[0]
    return ollama.Client(host=host)


def check_ollama_available() -> bool:
    """Return True if Ollama responds on localhost:11434."""
    try:
        req = urllib.request.Request(
            f"{OLLAMA_BASE_URL.rstrip('/')}/api/tags",
            method="GET",
        )
        with urllib.request.urlopen(req, timeout=2) as resp:
            return resp.status == 200
    except (urllib.error.URLError, OSError, TimeoutError):
        return False


def parse_json_from_response(text: str) -> Optional[Dict[str, Any]]:
    """
    Strip markdown fences and extract the first JSON object from text.
    """
    if not text:
        return None
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```\s*$", "", cleaned)
    match = re.search(r"\{[\s\S]*\}", cleaned)
    if not match:
        return None
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return None


def _build_prompt(
    wardrobe_items: List[Dict[str, Any]],
    mood: str,
    occasion: str,
    season: str,
) -> str:
    lines = [
        "You are a fashion stylist. Given the wardrobe below, propose ONE outfit.",
        "Return ONLY valid JSON with no preamble or markdown.",
        "Required JSON schema:",
        json.dumps(
            {
                "outfitName": "creative name",
                "itemIndices": [1, 2, 3],
                "description": "two sentences",
                "stylingTips": ["tip1", "tip2", "tip3"],
                "moodboard": "3 words",
                "colorStory": "one sentence",
                "missingPiece": "one item",
            },
            indent=2,
        ),
        f"Mood: {mood}",
        f"Occasion: {occasion}",
        f"Season: {season}",
        "",
        "Wardrobe (use 1-based indices in itemIndices):",
    ]
    for idx, it in enumerate(wardrobe_items, start=1):
        lines.append(
            f"{idx}. {it.get('name','')} | category={it.get('category')} | "
            f"colour={it.get('color')} | styles={it.get('style', [])}"
        )
    lines.append("")
    lines.append("itemIndices must reference only valid indices. Max 3 items.")
    return "\n".join(lines)


def _rule_based_outfit(wardrobe_items: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """
    Pick one Top, one Bottom or Dress, one Shoe when possible.
    Indices are 1-based in the output schema.
    """
    if not wardrobe_items:
        return None

    def first_idx(cat: str) -> Optional[int]:
        for i, it in enumerate(wardrobe_items, start=1):
            if it.get("category") == cat:
                return i
        return None

    top = first_idx("Tops") or first_idx("Outerwear")
    bottom = first_idx("Bottoms") or first_idx("Dresses")
    shoe = first_idx("Shoes")
    indices: List[int] = []
    if top:
        indices.append(top)
    if bottom:
        indices.append(bottom)
    if shoe:
        indices.append(shoe)
    if len(indices) < 1:
        indices = [1]
    name = "Quick Mix"
    names = [wardrobe_items[i - 1].get("name", "") for i in indices[:3]]
    return {
        "outfitName": name,
        "itemIndices": indices[:3],
        "description": f"Balanced look using: {', '.join(names)}.",
        "stylingTips": [
            "Keep accessories minimal.",
            "Match belt to shoes if possible.",
            "Check proportions between top and bottom.",
        ],
        "moodboard": "Simple · Clean · Ready",
        "colorStory": "Neutral harmony across selected pieces.",
        "missingPiece": "A statement accessory if the outfit feels plain.",
    }


def _outfit_dict_from_indices(
    wardrobe_items: List[Dict[str, Any]],
    indices: List[int],
    variant: int,
    source: str = "enumerate",
) -> Dict[str, Any]:
    """Build a full outfit payload from 1-based indices (max 3 items)."""
    idxs = [int(i) for i in indices[:3] if isinstance(i, (int, float)) and 1 <= int(i) <= len(wardrobe_items)]
    names = [str(wardrobe_items[i - 1].get("name", "")) for i in idxs]
    return {
        "outfitName": f"Look #{variant}",
        "itemIndices": idxs,
        "description": f"Combination from your wardrobe: {', '.join(names)}.",
        "stylingTips": [
            "Balance silhouette between the pieces you picked.",
            "Tie the look together with one repeated colour or texture.",
            "Add or remove a layer for comfort.",
        ],
        "moodboard": "Mix · Match · Yours",
        "colorStory": "Built entirely from items you already own.",
        "missingPiece": "A light layer or accessory if the weather changes.",
        "_source": source,
    }


def enumerate_all_outfits(
    wardrobe_items: List[Dict[str, Any]],
    max_outfits: int = MAX_ENUMERATED_OUTFITS,
) -> List[Dict[str, Any]]:
    """
    Enumerate distinct outfit combinations (top × bottom × shoe style slots).

    Slots: Tops/Outerwear, Bottoms/Dresses, Shoes. All valid Cartesian products
    are generated; capped at ``max_outfits``. Falls back to smaller tuples or
    single items when categories are missing.
    """
    if not wardrobe_items:
        return []

    n = len(wardrobe_items)
    tops = [
        i
        for i in range(1, n + 1)
        if wardrobe_items[i - 1].get("category") in ("Tops", "Outerwear")
    ]
    bottoms = [
        i
        for i in range(1, n + 1)
        if wardrobe_items[i - 1].get("category") in ("Bottoms", "Dresses")
    ]
    shoes = [i for i in range(1, n + 1) if wardrobe_items[i - 1].get("category") == "Shoes"]

    raw_combos: List[List[int]] = []
    seen: set[tuple[int, ...]] = set()

    def push(parts: List[int]) -> None:
        if len(raw_combos) >= max_outfits:
            return
        key = tuple(sorted(parts))
        if key in seen:
            return
        seen.add(key)
        raw_combos.append(parts)

    if tops and bottoms and shoes:
        for t in tops:
            for b in bottoms:
                for s in shoes:
                    push([t, b, s])
                    if len(raw_combos) >= max_outfits:
                        break
                if len(raw_combos) >= max_outfits:
                    break
            if len(raw_combos) >= max_outfits:
                break
    elif tops and bottoms:
        for t in tops:
            for b in bottoms:
                push([t, b])
                if len(raw_combos) >= max_outfits:
                    break
            if len(raw_combos) >= max_outfits:
                break
    elif tops and shoes:
        for t in tops:
            for s in shoes:
                push([t, s])
                if len(raw_combos) >= max_outfits:
                    break
            if len(raw_combos) >= max_outfits:
                break
    elif bottoms and shoes:
        for b in bottoms:
            for s in shoes:
                push([b, s])
                if len(raw_combos) >= max_outfits:
                    break
            if len(raw_combos) >= max_outfits:
                break
    elif tops:
        for t in tops:
            push([t])
    elif bottoms:
        for b in bottoms:
            push([b])
    elif shoes:
        for s in shoes:
            push([s])
    else:
        for i in range(1, n + 1):
            push([i])
            if len(raw_combos) >= max_outfits:
                break

    return [
        _outfit_dict_from_indices(wardrobe_items, combo, v + 1, "enumerate")
        for v, combo in enumerate(raw_combos)
    ]


def generate_multiple_outfits(
    wardrobe_items: List[Dict[str, Any]],
    mood: str,
    occasion: str,
    season: str,
    count: int = DEFAULT_MULTI_OUTFIT_COUNT,
    model: str = OLLAMA_MODEL,
) -> List[Dict[str, Any]]:
    """
    Produce up to ``count`` distinct outfits. Uses Ollama with de-duplication
    when available; fills with enumerated combinations if needed.
    """
    if not wardrobe_items:
        return []

    count = max(1, min(int(count), MAX_MULTI_OUTFIT_COUNT))

    if not check_ollama_available():
        return enumerate_all_outfits(wardrobe_items, max_outfits=max(count, MAX_ENUMERATED_OUTFITS))[
            :count
        ]

    results: List[Dict[str, Any]] = []
    seen: set[tuple[int, ...]] = set()

    try:
        client = _ollama_client()
    except Exception:
        return enumerate_all_outfits(wardrobe_items, max_outfits=max(count, MAX_ENUMERATED_OUTFITS))[
            :count
        ]

    max_attempts = max(count * 4, count + 5)
    for _ in range(max_attempts):
        if len(results) >= count:
            break
        avoid = ""
        if seen:
            avoid = (
                "\nDo not repeat these exact item index sets (order ignored): "
                + json.dumps([list(k) for k in seen], separators=(",", ":"))
            )
        prompt = (
            _build_prompt(wardrobe_items, mood, occasion, season)
            + avoid
            + f"\nThis is distinct idea #{len(results) + 1} of {count}. Use different items where possible."
        )
        try:
            resp = client.chat(
                model=model,
                messages=[{"role": "user", "content": prompt}],
            )
            content = ""
            if isinstance(resp, dict):
                content = (resp.get("message") or {}).get("content", "") or ""
            elif hasattr(resp, "message") and resp.message:
                content = getattr(resp.message, "content", "") or ""
            parsed = parse_json_from_response(content)
            if not parsed or not isinstance(parsed.get("itemIndices"), list):
                continue
            idxs = [
                int(x)
                for x in parsed["itemIndices"][:3]
                if isinstance(x, (int, float)) and 1 <= int(x) <= len(wardrobe_items)
            ]
            if not idxs:
                continue
            key = tuple(sorted(idxs))
            if key in seen:
                continue
            seen.add(key)
            parsed = {k: v for k, v in parsed.items() if k != "_source"}
            parsed["itemIndices"] = idxs
            parsed["_source"] = "ollama"
            results.append(parsed)
        except Exception:
            continue

    if len(results) < count:
        for eo in enumerate_all_outfits(wardrobe_items, max_outfits=MAX_ENUMERATED_OUTFITS):
            key = tuple(sorted(eo["itemIndices"]))
            if key in seen:
                continue
            seen.add(key)
            results.append(eo)
            if len(results) >= count:
                break

    return results[:count]


def generate_outfit(
    wardrobe_items: List[Dict[str, Any]],
    mood: str,
    occasion: str,
    season: str,
    model: str = OLLAMA_MODEL,
) -> Optional[Dict[str, Any]]:
    """
    Ask Ollama for JSON outfit; on failure or missing Ollama, use rule-based fallback.
    """
    if not wardrobe_items:
        return None

    if not check_ollama_available():
        out = _rule_based_outfit(wardrobe_items)
        if out:
            out["_source"] = "rules"
        return out

    try:
        client = _ollama_client()
        prompt = _build_prompt(wardrobe_items, mood, occasion, season)
        resp = client.chat(
            model=model,
            messages=[{"role": "user", "content": prompt}],
        )
        content = ""
        if isinstance(resp, dict):
            content = (resp.get("message") or {}).get("content", "") or ""
        elif hasattr(resp, "message") and resp.message:
            content = getattr(resp.message, "content", "") or ""
        parsed = parse_json_from_response(content)
        if parsed and isinstance(parsed.get("itemIndices"), list):
            parsed["_source"] = "ollama"
            return parsed
    except Exception:
        pass

    out = _rule_based_outfit(wardrobe_items)
    if out:
        out["_source"] = "rules"
    return out
