"""My Wardrobe tab: upload, CLIP analysis, grid, filter, delete."""
from __future__ import annotations

import io
from typing import Any, Dict, List

import streamlit as st
from PIL import Image

import clip_service
import storage
import utils
from components import wardrobe_card_html


CATEGORIES_FILTER: List[str] = [
    "All",
    "Tops",
    "Bottoms",
    "Dresses",
    "Outerwear",
    "Shoes",
    "Accessories",
    "Bags",
]


def render_wardrobe_tab(theme: str = "dark") -> None:
    """Render the full wardrobe tab UI."""
    st.markdown("### 👗 My Wardrobe")
    st.caption("Upload photos — CLIP analyses each item locally. No API keys.")

    # Flash messages after a processed upload (survives one rerun)
    flash = st.session_state.pop("_wardrobe_upload_flash", None)
    if flash:
        added = int(flash.get("added", 0))
        err_list: List[str] = list(flash.get("errors", []))
        if added > 0:
            st.success(f"✓ Added **{added}** piece(s) to your wardrobe.")
            toast = getattr(st, "toast", None)
            if callable(toast):
                # Streamlit only allows certain single-character emojis as icon; omit to avoid errors.
                toast(f"Saved {added} item(s)")
        for line in err_list:
            st.warning(line)

    # Bump uploader widget key after each batch so Streamlit does not re-process
    # the same files on every script rerun (fixes duplicate wardrobe entries).
    if "wardrobe_uploader_id" not in st.session_state:
        st.session_state["wardrobe_uploader_id"] = 0

    uid = int(st.session_state["wardrobe_uploader_id"])
    st.markdown('<div class="wardrobe-upload-panel">', unsafe_allow_html=True)
    uploaded = st.file_uploader(
        "Drop images here or click to browse",
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=True,
        key=f"wardrobe_uploader_{uid}",
        help="Up to 10 MB each · JPG, PNG, WebP",
    )
    st.markdown("</div>", unsafe_allow_html=True)

    nonce = int(st.session_state.get("wardrobe_clear_nonce", 0))
    with st.expander("Remove all uploaded photos", expanded=False):
        st.caption(
            "Permanently deletes every item in your wardrobe from this device. "
            "Saved outfits may reference missing items."
        )
        confirm = st.checkbox(
            "I understand all wardrobe photos will be removed",
            key=f"wardrobe_clear_confirm_{nonce}",
        )
        if st.button("Remove all wardrobe items", type="primary", disabled=not confirm):
            storage.clear_wardrobe()
            st.session_state["wardrobe_clear_nonce"] = nonce + 1
            st.success("All wardrobe items were removed.")
            st.rerun()

    if uploaded:
        upload_errors: List[str] = []
        added_count = 0
        progress = st.progress(0.0, text="Ready")
        total = len(uploaded)
        for idx, file in enumerate(uploaded):
            progress.progress((idx) / max(total, 1), text=f"Analysing {file.name}…")
            raw = file.getvalue()
            ok, msg = utils.validate_file(file.name, len(raw), file.type)
            if not ok:
                upload_errors.append(f"{file.name}: {msg}")
                continue
            try:
                pil = Image.open(io.BytesIO(raw)).convert("RGB")
                jpeg_bytes = utils.resize_image(pil)
            except Exception as e:
                upload_errors.append(f"{file.name}: {e}")
                continue
            analysis = clip_service.analyse_clothing_item(jpeg_bytes, "image/jpeg")
            analysis.pop("_raw_category", None)
            analysis["image_b64"] = utils.image_to_b64(jpeg_bytes)
            analysis["original_filename"] = file.name
            storage.add_wardrobe_item(analysis)
            added_count += 1
        progress.progress(1.0, text="Done")
        st.session_state["wardrobe_uploader_id"] = uid + 1
        st.session_state["_wardrobe_upload_flash"] = {
            "added": added_count,
            "errors": upload_errors,
        }
        st.rerun()

    items = storage.load_wardrobe()
    counts = utils.count_by_category(items)
    st.markdown('<p class="section-label">Wardrobe stats</p>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Total pieces", len(items))
    with c2:
        st.metric("Tops", counts.get("Tops", 0))
    with c3:
        st.metric("Bottoms", counts.get("Bottoms", 0))
    with c4:
        st.metric("Shoes", counts.get("Shoes", 0))

    st.markdown("---")
    st.markdown('<p class="section-label">Browse & filter</p>', unsafe_allow_html=True)
    search = st.text_input("Search", placeholder="Name, colour, tag…", key="wardrobe_search")
    cat = st.radio("Category", CATEGORIES_FILTER, horizontal=True, key="wardrobe_cat")

    filtered = utils.filter_wardrobe(
        items,
        None if cat == "All" else cat,
        search,
    )

    if not items:
        st.markdown(
            '<div class="empty-wardrobe">'
            "<p><strong>Your wardrobe is empty</strong></p>"
            "<p>Upload a few garment photos above — CLIP will tag category, colour, and style.</p>"
            "</div>",
            unsafe_allow_html=True,
        )
        return

    if not filtered:
        st.info("No items match your search or filter. Try clearing filters.")

    cols = st.columns(4)
    for i, it in enumerate(filtered):
        col = cols[i % 4]
        with col:
            conf = float(it.get("clip_confidence", 0)) * 100
            st.markdown(
                wardrobe_card_html(it, conf, str(it.get("id", "")), theme=theme),
                unsafe_allow_html=True,
            )
            if st.button("Remove", key=f"del_{it.get('id')}", use_container_width=True):
                storage.delete_wardrobe_item(str(it.get("id")))
                st.rerun()

    st.caption("CLIP confidence is shown as a percentage on each card.")
