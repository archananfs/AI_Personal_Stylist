"""Recommendation engine: rule-based outfit generator + ML-based similarity."""
from typing import List, Optional, Tuple

from src.feature_extraction import embedding_from_json

# Canonical categories: tshirt, tops, bottoms, shoes, bags
# Rule-based: valid outfit templates use these categories
OUTFIT_RULES = [
    {"occasion": "casual", "types": ["tshirt", "bottoms", "shoes"]},
    {"occasion": "casual", "types": ["tops", "bottoms", "shoes"]},
    {"occasion": "formal", "types": ["tops", "bottoms", "shoes"]},
    {"occasion": "formal", "types": ["tops", "shoes"]},
    {"occasion": "formal", "types": ["dresses", "shoes"]},
    {"occasion": "work", "types": ["tops", "bottoms", "shoes"]},
    {"occasion": "sporty", "types": ["tshirt", "bottoms", "shoes"]},
    {"occasion": "party", "types": ["tops", "shoes"]},
    {"occasion": "party", "types": ["dresses", "shoes"]},
    {"occasion": "party", "types": ["tops", "bottoms", "shoes"]},
]

# Item type (from API): tshirt, tops, bottoms, shoes, bags, dresses, jackets, accessories
TYPE_ALIASES = {
    "tshirt": ["tshirt"],
    "tops": ["tops"],
    "bottoms": ["bottoms"],
    "shoes": ["shoes"],
    "bags": ["bags"],
    "dresses": ["dresses"],
    "jackets": ["jackets"],
    "accessories": ["accessories"],
}


def _normalize_type(t: str) -> str:
    t = t.lower().strip()
    for group, aliases in TYPE_ALIASES.items():
        if t in aliases:
            return group
    return t


def _type_matches(rule_type: str, item_type: str) -> bool:
    r = rule_type.lower().strip()
    i = _normalize_type(item_type)
    return r == i or (r in TYPE_ALIASES and item_type.lower().strip() in TYPE_ALIASES.get(r, []))


def cosine_similarity(a: List[float], b: List[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = sum(x * x for x in a) ** 0.5
    nb = sum(x * x for x in b) ** 0.5
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def rule_based_outfit_generator(
    items: List[dict],
    occasion: Optional[str] = None,
    top_k: int = 5,
) -> List[Tuple[List[dict], float, str]]:
    """
    items: list of dicts with keys id, clothing_type, color, pattern, season, style, embedding_vector (optional).
    Returns list of (outfit_items, score, occasion).
    """
    results = []
    rules = [r for r in OUTFIT_RULES if occasion is None or r["occasion"] == occasion]
    if not rules:
        rules = OUTFIT_RULES

    for rule in rules:
        required = rule["types"]
        chosen = []
        used_ids = set()
        for req_type in required:
            for item in items:
                if item["id"] in used_ids:
                    continue
                if _type_matches(req_type, item.get("clothing_type", "")):
                    chosen.append(item)
                    used_ids.add(item["id"])
                    break
        if len(chosen) >= min(2, len(required)):  # at least 2 items
            score = 0.7 + 0.1 * len(chosen)
            results.append((chosen, score, rule["occasion"]))

    results.sort(key=lambda x: -x[1])
    return results[:top_k]


def ml_similarity_outfit(
    items: List[dict],
    occasion: Optional[str] = None,
    top_k: int = 5,
    seed_item_id: Optional[int] = None,
) -> List[Tuple[List[dict], float, str]]:
    """
    Build outfits by picking one item per category, then filling rest by embedding similarity.
    """
    by_type = {}
    for item in items:
        t = _normalize_type(item.get("clothing_type", "other"))
        if t not in by_type:
            by_type[t] = []
        by_type[t].append(item)

    # Prefer templates that we have items for
    results = []
    for rule in OUTFIT_RULES:
        if occasion and rule["occasion"] != occasion:
            continue
        required = rule["types"]
        chosen = []
        used_ids = set()
        for req_type in required:
            group = _normalize_type(req_type)
            candidates = by_type.get(group) or [
                i for i in items
                if _type_matches(req_type, i.get("clothing_type", ""))
            ]
            best = None
            best_sim = -1.0
            for c in candidates:
                if c["id"] in used_ids:
                    continue
                emb = embedding_from_json(c.get("embedding_vector")) if isinstance(c.get("embedding_vector"), str) else c.get("embedding_vector")
                if seed_item_id and chosen:
                    seed_emb = None
                    for it in items:
                        if it["id"] == seed_item_id:
                            emb_s = it.get("embedding_vector")
                            seed_emb = embedding_from_json(emb_s) if isinstance(emb_s, str) else emb_s
                            break
                    if seed_emb and emb:
                        sim = cosine_similarity(seed_emb, emb)
                        if sim > best_sim:
                            best_sim = sim
                            best = c
                    else:
                        best = c
                        break
                else:
                    best = c
                    break
            if best:
                chosen.append(best)
                used_ids.add(best["id"])
        if len(chosen) >= 2:
            score = 0.6 + 0.15 * len(chosen) + min(0.2, best_sim * 0.2) if best_sim >= 0 else 0.75
            results.append((chosen, score, rule["occasion"]))

    results.sort(key=lambda x: -x[1])
    return results[:top_k]


def hybrid_recommend(
    items: List[dict],
    occasion: Optional[str] = None,
    top_k: int = 5,
    use_ml: bool = True,
) -> List[Tuple[List[dict], float, str]]:
    """Combine rule-based and ML-based suggestions, deduplicate, rank."""
    rule_outfits = rule_based_outfit_generator(items, occasion=occasion, top_k=top_k * 2)
    if use_ml:
        ml_outfits = ml_similarity_outfit(items, occasion=occasion, top_k=top_k * 2)
        seen = set()
        combined = []
        for outfit_list, score, occ in rule_outfits + ml_outfits:
            key = tuple(sorted((item["id"] for item in outfit_list)))
            if key not in seen:
                seen.add(key)
                combined.append((outfit_list, score, occ))
        combined.sort(key=lambda x: -x[1])
        return combined[:top_k]
    return rule_outfits[:top_k]
