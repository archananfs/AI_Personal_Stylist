"""Shop & inspiration tab."""
from __future__ import annotations

import streamlit as st

from constants import INSPIRATION, PRODUCT_RECS
from components import inspiration_card_html, product_card_html


def render_shop_tab(theme: str = "dark") -> None:
    """Inspiration grid + product recommendations."""
    st.markdown("### 🛍 Shop & Inspo")

    if "inspo_saved" not in st.session_state:
        st.session_state["inspo_saved"] = set()

    st.markdown("#### Inspiration")
    cols = st.columns(3)
    for i, entry in enumerate(INSPIRATION):
        saved = entry["id"] in st.session_state["inspo_saved"]
        with cols[i % 3]:
            st.markdown(
                inspiration_card_html(entry, saved=saved, theme=theme),
                unsafe_allow_html=True,
            )
            if st.button("Toggle ♥", key=f"heart_{entry['id']}"):
                sid = entry["id"]
                if sid in st.session_state["inspo_saved"]:
                    st.session_state["inspo_saved"].discard(sid)
                else:
                    st.session_state["inspo_saved"].add(sid)
                st.rerun()

    st.markdown("---")
    st.markdown("#### Product ideas")
    cat_filter = st.selectbox(
        "Filter",
        ["All", "Tops", "Bottoms", "Shoes", "Bags", "Accessories"],
        key="shop_cat",
    )
    prods = PRODUCT_RECS
    if cat_filter != "All":
        prods = [p for p in PRODUCT_RECS if p.get("category") == cat_filter]

    pc = st.columns(4)
    for i, p in enumerate(prods[:8]):
        with pc[i % 4]:
            st.markdown(product_card_html(p, theme=theme), unsafe_allow_html=True)
