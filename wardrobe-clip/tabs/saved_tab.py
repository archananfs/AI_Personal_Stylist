"""Saved outfits tab."""
from __future__ import annotations

from typing import Any, Dict, List

import streamlit as st

import storage
from components import outfit_card_html


def render_saved_tab(theme: str = "dark") -> None:
    """Grid of saved outfits with remove."""
    st.markdown("### ♡ Saved Looks")
    outfits: List[Dict[str, Any]] = storage.load_outfits()
    wardrobe = storage.load_wardrobe()

    if not outfits:
        st.info("No saved outfits yet. Generate a look and tap ♡ Save this look.")
        return

    for o in outfits:
        idxs = o.get("itemIndices") or []
        b64s: List[str] = []
        for idx in idxs[:3]:
            if isinstance(idx, int) and 1 <= idx <= len(wardrobe):
                b64s.append(wardrobe[idx - 1].get("image_b64", ""))
        st.markdown(outfit_card_html(o, b64s, theme=theme), unsafe_allow_html=True)
        if st.button("Remove", key=f"rm_out_{o.get('id')}"):
            storage.delete_outfit(str(o.get("id")))
            st.rerun()
