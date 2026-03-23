"""
Wardrobe CLIP — Streamlit entry point.
Local CLIP + optional Ollama; JSON persistence.
"""
from __future__ import annotations

import streamlit as st

from constants import hero_markdown, theme_css
from tabs.generate_tab import render_generate_tab
from tabs.saved_tab import render_saved_tab
from tabs.shop_tab import render_shop_tab
from tabs.wardrobe_tab import render_wardrobe_tab


def _active_theme() -> str:
    """Return ``dark`` or ``light`` from session state."""
    return "light" if st.session_state.get("ui_theme") == "Light" else "dark"


def main() -> None:
    """Configure page, inject theme, render tabs."""
    st.set_page_config(
        page_title="Wardrobe CLIP",
        page_icon="✦",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    st.session_state.setdefault("ui_theme", "Dark")
    _, theme_col = st.columns([3.2, 1])
    with theme_col:
        st.radio(
            "Appearance",
            ["Dark", "Light"],
            key="ui_theme",
            horizontal=True,
            help="Switch between dark and light UI",
        )

    theme = _active_theme()
    st.markdown(f"<style>{theme_css(theme)}</style>", unsafe_allow_html=True)
    st.markdown(hero_markdown(theme), unsafe_allow_html=True)

    with st.sidebar:
        st.markdown("### First run")
        st.info(
            "Downloading CLIP model (~350 MB) on first run… "
            "CPU only; be patient while weights load."
        )

    t1, t2, t3, t4 = st.tabs(
        ["👗 My Wardrobe", "✦ Generate Outfit", "♡ Saved Looks", "🛍 Shop & Inspo"]
    )
    with t1:
        render_wardrobe_tab(theme)
    with t2:
        render_generate_tab(theme)
    with t3:
        render_saved_tab(theme)
    with t4:
        render_shop_tab(theme)


if __name__ == "__main__":
    main()
