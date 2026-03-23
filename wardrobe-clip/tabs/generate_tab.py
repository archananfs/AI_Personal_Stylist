"""Generate outfit tab: controls + Ollama / rule-based result."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

import streamlit as st

import ollama_service
import storage
from constants import (
    MAX_ENUMERATED_OUTFITS,
    MAX_MULTI_OUTFIT_COUNT,
    OLLAMA_BASE_URL,
)

MOODS = [
    "Casual Chic",
    "Office Ready",
    "Date Night",
    "Weekend Vibes",
    "Street Style",
    "Minimalist",
    "Boho Free",
    "Smart Casual",
]

OCCASIONS = ["Work", "Brunch", "Party", "Travel", "Gym", "Beach", "Formal", "Everyday"]
SEASONS = ["Spring", "Summer", "Autumn", "Winter", "All Season"]


def render_generate_tab(theme: str = "dark") -> None:
    """Outfit generation UI."""
    st.markdown("### ✦ Generate Outfit")

    wardrobe = storage.load_wardrobe()
    ollama_ok = ollama_service.check_ollama_available()
    status = "🟢 Ollama connected" if ollama_ok else "🟠 Ollama not running"
    st.caption(f"{status} · {OLLAMA_BASE_URL}")

    if not ollama_ok:
        st.warning(
            "Ollama not detected — using rule-based outfit suggestions. "
            "Install from ollama.ai and run `ollama pull llama3.2` for AI outfits."
        )

    left, right = st.columns([1, 1.2])

    with left:
        mood = st.radio("Style mood", MOODS, key="gen_mood")
        occasion = st.selectbox("Occasion", OCCASIONS, key="gen_occ")
        season = st.selectbox("Season", SEASONS, key="gen_season")

        st.markdown("**Single look**")
        go = st.button("✦ Generate one outfit", type="primary", use_container_width=True)

        st.markdown("**Multiple looks**")
        n_ideas = st.number_input(
            "How many different ideas?",
            min_value=2,
            max_value=MAX_MULTI_OUTFIT_COUNT,
            value=3,
            key="gen_n_ideas",
            help="Ollama will try to vary combinations; gaps are filled from all valid combos.",
        )
        go_multi = st.button(
            "Generate multiple outfits",
            use_container_width=True,
            help="Uses Ollama when available, otherwise picks distinct combinations from your wardrobe.",
        )

        st.markdown("**All combinations**")
        st.caption(
            f"Every valid mix of top × bottom × shoes (up to {MAX_ENUMERATED_OUTFITS}), "
            "using local rules only — fast and complete."
        )
        go_all = st.button(
            "List all possible outfits",
            use_container_width=True,
        )

    with right:
        if go:
            if not wardrobe:
                st.error("Add items to your wardrobe first.")
            else:
                with st.spinner("Styling your look…"):
                    result = ollama_service.generate_outfit(wardrobe, mood, occasion, season)
                st.session_state["gen_results"] = {
                    "mode": "single",
                    "items": [result] if result else [],
                }

        if go_multi:
            if not wardrobe:
                st.error("Add items to your wardrobe first.")
            else:
                with st.spinner(f"Generating {int(n_ideas)} outfit ideas…"):
                    items = ollama_service.generate_multiple_outfits(
                        wardrobe, mood, occasion, season, count=int(n_ideas)
                    )
                st.session_state["gen_results"] = {"mode": "multi", "items": items}

        if go_all:
            if not wardrobe:
                st.error("Add items to your wardrobe first.")
            else:
                with st.spinner("Building every valid combination…"):
                    items = ollama_service.enumerate_all_outfits(
                        wardrobe, max_outfits=MAX_ENUMERATED_OUTFITS
                    )
                st.session_state["gen_results"] = {"mode": "all", "items": items}

        _render_results_panel(wardrobe, theme, ollama_ok)


def _render_results_panel(
    wardrobe: List[Dict[str, Any]],
    theme: str,
    ollama_ok: bool,
) -> None:
    """Show single or multiple outfit results from session state."""
    bundle: Optional[Dict[str, Any]] = st.session_state.get("gen_results")
    if not bundle:
        return

    items: List[Dict[str, Any]] = bundle.get("items") or []
    mode = bundle.get("mode", "single")
    if not items:
        st.info("No outfit could be generated. Add more wardrobe items.")
        return

    if mode == "single":
        r = items[0]
        used_llm = r.get("_source") == "ollama"
        _show_outfit_result(wardrobe, r, used_llm, theme, key_suffix="single")
        return

    label = "Possible outfits from your wardrobe" if mode == "all" else "Your outfit ideas"
    st.markdown(f"#### {label}")
    st.caption(f"Showing **{len(items)}** look(s).")
    if mode == "multi" and not ollama_ok:
        st.info("Multiple ideas from **enumerated combinations** (Ollama offline).")
    elif mode == "multi":
        st.caption("Ideas may mix Ollama suggestions and combination fill-ins.")

    for i, r in enumerate(items):
        used_llm = r.get("_source") == "ollama"
        with st.expander(
            f"{r.get('outfitName', f'Outfit {i + 1}')}",
            expanded=(mode == "all" and i < 3) or (mode == "multi" and i == 0),
        ):
            _show_outfit_result(wardrobe, r, used_llm, theme, key_suffix=f"m{i}")


def _show_outfit_result(
    wardrobe: List[Dict[str, Any]],
    result: Dict[str, Any],
    used_ollama: bool,
    theme: str = "dark",
    key_suffix: str = "single",
) -> None:
    """Render one outfit card with thumbnails and save."""
    display = {k: v for k, v in result.items() if k != "_source"}
    if key_suffix == "single":
        if not used_ollama:
            st.info("Rule-based suggestion (local logic).")

    name = display.get("outfitName", "Your outfit")
    if key_suffix != "single":
        st.markdown(f"**{name}**")
    else:
        st.markdown(f"#### {name}")
    st.write(display.get("description", ""))
    st.caption(f"**Moodboard:** {display.get('moodboard', '')}")
    st.caption(f"**Colour story:** {display.get('colorStory', '')}")

    indices = display.get("itemIndices") or []
    border = "rgba(255,255,255,0.14)" if theme != "light" else "rgba(0,0,0,0.1)"
    imgs_html = '<div style="display:flex;gap:8px;flex-wrap:wrap;">'
    for idx in indices[:3]:
        if isinstance(idx, int) and 1 <= idx <= len(wardrobe):
            it = wardrobe[idx - 1]
            b64 = it.get("image_b64", "")
            imgs_html += (
                f'<img src="data:image/jpeg;base64,{b64}" '
                f'style="width:120px;height:120px;object-fit:cover;border-radius:12px;border:1px solid {border};"/>'
            )
    imgs_html += "</div>"
    st.markdown(imgs_html, unsafe_allow_html=True)

    with st.expander("Styling tips & details"):
        for t in display.get("stylingTips") or []:
            st.write(f"• {t}")
        st.write(f"**Missing piece:** {display.get('missingPiece', '')}")

    st.markdown("**Items used**")
    for idx in indices[:3]:
        if isinstance(idx, int) and 1 <= idx <= len(wardrobe):
            it = wardrobe[idx - 1]
            st.write(f"- {it.get('name')} ({it.get('category')})")

    if st.button("♡ Save this look", key=f"save_look_{key_suffix}"):
        storage.add_outfit(dict(display))
        st.success("Saved to ♡ Saved Looks")
