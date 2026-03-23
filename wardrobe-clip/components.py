"""
HTML snippets for Streamlit markdown (unsafe_allow_html).

Indented HTML is wrapped with textwrap.dedent: leading spaces in Markdown become
code blocks, which caused raw HTML to display as text in white boxes.
"""
from __future__ import annotations

import html
import textwrap
from typing import Any, Dict, List

from constants import CARD_THEME


def _palette(theme: str) -> Dict[str, str]:
    """Resolve theme name to colour dict (defaults to dark)."""
    t = "light" if (theme or "").lower() == "light" else "dark"
    return CARD_THEME[t]


def _html(s: str) -> str:
    """Strip common indent so Markdown does not treat HTML as a code block."""
    return textwrap.dedent(s).strip()


def tag_badge_html(text: str, theme: str = "dark") -> str:
    """Return a small pill badge span."""
    safe = html.escape(text)
    c = _palette(theme)
    return (
        f'<span style="display:inline-block;padding:2px 10px;border-radius:24px;'
        f'background:{c["badge_bg"]};color:{c["badge_text"]};font-size:12px;">{safe}</span>'
    )


def wardrobe_card_html(
    item: Dict[str, Any],
    confidence_pct: float,
    item_id: str,
    theme: str = "dark",
) -> str:
    """Single wardrobe card with image, name, category, confidence badge."""
    c = _palette(theme)
    name = html.escape(str(item.get("name", "")))
    cat = html.escape(str(item.get("category", "")))
    b64 = item.get("image_b64", "")
    conf = html.escape(f"{confidence_pct:.0f}%")
    styles = item.get("style") or []
    tags_html = ""
    if isinstance(styles, list):
        for s in styles[:3]:
            tags_html += (
                f'<span style="font-size:10px;color:{c["tag"]};margin-right:6px;">'
                f"{html.escape(str(s))}</span>"
            )
    colour = html.escape(str(item.get("color", "")))
    return _html(
        f"""
        <div class="wc-card" style="position:relative;border-radius:16px;overflow:hidden;border:1px solid {c["wc_border"]};background:{c["wc_bg"]};">
        <div style="position:relative;">
        <img src="data:image/jpeg;base64,{b64}" style="width:100%;aspect-ratio:1;object-fit:cover;display:block;" alt="{name}"/>
        <span style="position:absolute;top:8px;right:8px;font-size:11px;font-weight:600;color:#0d0d0d;background:linear-gradient(135deg,#e8c9a8,#d4a574);padding:4px 9px;border-radius:10px;box-shadow:0 2px 8px rgba(0,0,0,0.35);">{conf}</span>
        </div>
        <div style="padding:12px 14px 14px;">
        <div style="font-weight:600;color:{c["title"]};font-size:15px;line-height:1.25;font-family:'Cormorant Garamond',serif;">{name}</div>
        <div style="color:{c["sub"]};font-size:12px;margin-top:6px;display:flex;align-items:center;gap:6px;flex-wrap:wrap;">
        <span style="color:{c["cat"]};font-weight:500;">{cat}</span>
        <span style="opacity:0.5;">·</span>
        <span>{colour}</span>
        </div>
        <div style="margin-top:8px;line-height:1.4;">{tags_html}</div>
        </div>
        <input type="hidden" data-item-id="{html.escape(item_id)}"/>
        </div>
        """
    )


def outfit_card_html(
    outfit: Dict[str, Any],
    image_b64_list: List[str],
    expanded: bool = False,
    theme: str = "dark",
) -> str:
    """Saved outfit card with collage and expandable details."""
    c = _palette(theme)
    title = html.escape(str(outfit.get("outfitName", "Outfit")))
    desc = html.escape(str(outfit.get("description", "")))
    tips = outfit.get("stylingTips") or []
    tips_html = "".join(f"<li>{html.escape(str(t))}</li>" for t in tips)
    imgs = ""
    for b in image_b64_list[:3]:
        imgs += f'<img src="data:image/jpeg;base64,{b}" style="width:32%;aspect-ratio:1;object-fit:cover;border-radius:8px;margin-right:2%;"/>'
    return _html(
        f"""
        <div style="border-radius:16px;border:1px solid {c["outfit_border"]};background:{c["outfit_bg"]};padding:16px;margin-bottom:16px;">
        <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px;">{imgs}</div>
        <div style="font-family:'Cormorant Garamond',serif;font-size:22px;color:{c["cat"]};">{title}</div>
        <p style="color:{c["outfit_desc"]};font-size:14px;">{desc}</p>
        <details style="color:{c["outfit_text"]};">
        <summary style="cursor:pointer;color:{c["cat"]};">Styling tips</summary>
        <ul style="margin-top:8px;">{tips_html}</ul>
        </details>
        </div>
        """
    )


def product_card_html(product: Dict[str, Any], theme: str = "dark") -> str:
    """Mock product recommendation card."""
    c = _palette(theme)
    name = html.escape(str(product.get("name", "")))
    brand = html.escape(str(product.get("brand", "")))
    price = html.escape(str(product.get("price", "")))
    return _html(
        f"""
        <div style="border-radius:16px;border:1px solid {c["product_border"]};background:{c["product_bg"]};padding:14px;">
        <div style="font-weight:600;color:{c["product_name"]};">{name}</div>
        <div style="color:{c["product_muted"]};font-size:13px;margin-top:4px;">{brand}</div>
        <div style="color:{c["cat"]};margin-top:8px;font-size:15px;">{price}</div>
        </div>
        """
    )


def inspiration_card_html(entry: Dict[str, Any], saved: bool, theme: str = "dark") -> str:
    """Inspiration tile with heart state."""
    c = _palette(theme)
    title = html.escape(str(entry.get("title", "")))
    url = html.escape(str(entry.get("url", "")))
    heart = "♥" if saved else "♡"
    shadow = "0 0 6px #000" if theme != "light" else "0 0 4px rgba(255,255,255,0.9)"
    return _html(
        f"""
        <div style="position:relative;border-radius:16px;overflow:hidden;border:1px solid {c["product_border"]};">
        <img src="{url}" style="width:100%;aspect-ratio:3/4;object-fit:cover;" alt="{title}"/>
        <div style="position:absolute;top:8px;right:8px;font-size:22px;color:{c["cat"]};text-shadow:{shadow};">{heart}</div>
        <div style="padding:10px;background:{c["inspo_title_bg"]};color:{c["inspo_title"]};font-size:13px;">{title}</div>
        </div>
        """
    )
