"""
Streamlit Analytics Dashboard for AI Personal Stylist.
Wardrobe overview, color distribution, category stats, outfit suggestions, compatibility scores.
"""
import os
import requests
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="AI Stylist Dashboard", page_icon="👔", layout="wide")
st.title("👔 AI Personal Stylist – Analytics Dashboard")
st.markdown("Wardrobe overview, style analytics, and outfit recommendations.")

# Sidebar: auth (simplified – use token for demo)
st.sidebar.header("Session")
token = st.sidebar.text_input("API Token (optional)", type="password", help="Bearer token from /token")
if not token:
    st.sidebar.warning("Enter token from API login to load your wardrobe.")
    st.info("Register and login via API to get a token, then paste it in the sidebar.")
    st.stop()

headers = {"Authorization": f"Bearer {token}"}


def api_get(path: str):
    r = requests.get(f"{API_URL}{path}", headers=headers, timeout=10)
    if r.status_code == 401:
        st.error("Invalid or expired token. Please login again.")
        st.stop()
    r.raise_for_status()
    return r.json()


def api_post(path: str, json_data: dict = None):
    r = requests.post(f"{API_URL}{path}", headers=headers, json=json_data or {}, timeout=30)
    if r.status_code == 401:
        st.error("Invalid or expired token.")
        st.stop()
    r.raise_for_status()
    return r.json() if r.content else {}


# Fetch wardrobe
try:
    wardrobe = api_get("/wardrobe")
except Exception as e:
    st.error(f"Could not load wardrobe: {e}")
    st.stop()

if not wardrobe:
    st.warning("Your wardrobe is empty. Upload clothing images via the API or frontend.")
    st.stop()

df = pd.DataFrame(wardrobe)

# Metrics row
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Items", len(df))
col2.metric("Categories", df["clothing_type"].nunique() if "clothing_type" in df.columns else 0)
col3.metric("Colors", df["color"].nunique() if "color" in df.columns else 0)
col4.metric("Styles", df["style"].nunique() if "style" in df.columns else 0)

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "🎨 Colors & Categories", "👗 Outfit Suggestions", "📁 Saved Outfits"])

with tab1:
    st.subheader("Wardrobe overview")
    if not df.empty:
        cols = ["id", "clothing_type", "display_name", "color", "pattern", "season", "style"]
st.dataframe(df[[c for c in cols if c in df.columns]], use_container_width=True)

with tab2:
    st.subheader("Color distribution")
    if "color" in df.columns and not df["color"].empty:
        color_counts = df["color"].value_counts().reset_index()
        color_counts.columns = ["color", "count"]
        fig = px.bar(color_counts, x="color", y="count", color="count", title="Items by color")
        st.plotly_chart(fig, use_container_width=True)
    st.subheader("Clothing category statistics")
    if "clothing_type" in df.columns and not df["clothing_type"].empty:
        type_counts = df["clothing_type"].value_counts().reset_index()
        type_counts.columns = ["type", "count"]
        fig2 = px.pie(type_counts, values="count", names="type", title="Items by category")
        st.plotly_chart(fig2, use_container_width=True)
    if "style" in df.columns and not df["style"].empty:
        style_counts = df["style"].value_counts().reset_index()
        style_counts.columns = ["style", "count"]
        fig3 = px.bar(style_counts, x="style", y="count", title="Items by style")
        st.plotly_chart(fig3, use_container_width=True)

with tab3:
    st.subheader("Generate outfit suggestions")
    occasion = st.selectbox(
        "Occasion",
        ["casual", "formal", "work", "sporty", "party", None],
        format_func=lambda x: "Any" if x is None else x.capitalize(),
    )
    top_k = st.slider("Number of suggestions", 1, 10, 5)
    if st.button("Generate outfits"):
        with st.spinner("Generating..."):
            try:
                body = {"occasion": occasion, "top_k": top_k}
                result = api_post("/generate-outfit", body)
                suggestions = result.get("suggestions", [])
                if not suggestions:
                    st.info("No suggestions. Add more diverse items to your wardrobe.")
                for i, s in enumerate(suggestions):
                    with st.expander(f"Suggestion {i+1} – {s.get('occasion', 'N/A')} (score: {s.get('score', 0)})"):
                        st.write(s.get("reason", ""))
                        items = s.get("items", [])
                        cols = st.columns(min(len(items), 4))
                        for j, item in enumerate(items):
                            with cols[j % len(cols)]:
                                st.caption(f"{item.get('display_name') or item.get('clothing_type', '')} – {item.get('color', '')}")
                                img_url = item.get("image_url", "")
                                if img_url and img_url.startswith("/"):
                                    img_url = f"{API_URL}{img_url}"
                                if img_url:
                                    try:
                                        r = requests.get(img_url, timeout=5)
                                        if r.status_code == 200:
                                            st.image(r.content, width=120)
                                    except Exception:
                                        st.write("(image not loaded)")
            except Exception as e:
                st.error(str(e))

with tab4:
    st.subheader("Saved outfits")
    try:
        outfits = api_get("/outfits")
        if not outfits:
            st.info("No saved outfits yet. Save an outfit from the main app.")
        for o in outfits:
            with st.expander(f"{o.get('occasion', '')} – {o.get('name', 'Unnamed')}"):
                items = o.get("items", [])
                for it in items:
                    st.write(f"- {it.get('display_name') or it.get('clothing_type')} ({it.get('color')})")
    except Exception as e:
        st.error(str(e))
