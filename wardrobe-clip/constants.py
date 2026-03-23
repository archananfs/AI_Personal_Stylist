"""
Application constants: CLIP/Ollama config, category mapping, mock data, and theme CSS.
"""
from __future__ import annotations

from typing import Any, Dict, List

# Colours for HTML cards (Streamlit components bypass global CSS in places)
CARD_THEME: Dict[str, Dict[str, str]] = {
    "dark": {
        "wc_bg": "linear-gradient(180deg,#2e2a24,#1f1d1a)",
        "wc_border": "rgba(255,255,255,0.14)",
        "title": "#faf7f2",
        "sub": "#d8d0c6",
        "cat": "#f0c88c",
        "tag": "#c9c0b4",
        "outfit_bg": "#242018",
        "outfit_border": "rgba(255,255,255,0.12)",
        "outfit_desc": "#d2cac0",
        "outfit_text": "#f2ebe3",
        "product_bg": "#242018",
        "product_border": "rgba(255,255,255,0.12)",
        "product_name": "#faf7f2",
        "product_muted": "#cfc6ba",
        "inspo_title_bg": "#242018",
        "inspo_title": "#f2ebe3",
        "badge_bg": "rgba(240,200,140,0.22)",
        "badge_text": "#f5d4a8",
    },
    "light": {
        "wc_bg": "linear-gradient(180deg,#ffffff,#f7f4ef)",
        "wc_border": "rgba(0,0,0,0.08)",
        "title": "#1c1814",
        "sub": "#4a433c",
        "cat": "#8b5a2b",
        "tag": "#6b635c",
        "outfit_bg": "#ffffff",
        "outfit_border": "rgba(0,0,0,0.08)",
        "outfit_desc": "#4a433c",
        "outfit_text": "#1c1814",
        "product_bg": "#ffffff",
        "product_border": "rgba(0,0,0,0.08)",
        "product_name": "#1c1814",
        "product_muted": "#5c534c",
        "inspo_title_bg": "#faf8f5",
        "inspo_title": "#1c1814",
        "badge_bg": "rgba(139,90,43,0.12)",
        "badge_text": "#6b4513",
    },
}

# ── Model & paths ───────────────────────────────────────────────────────────
CLIP_MODEL_NAME: str = "ViT-B/32"
OLLAMA_MODEL: str = "llama3.2"
OLLAMA_BASE_URL: str = "http://localhost:11434"
IMAGE_SIZE: tuple[int, int] = (224, 224)
MAX_FILE_SIZE_MB: int = 10
ACCEPTED_IMAGE_TYPES: List[str] = ["jpg", "jpeg", "png", "webp"]
WARDROBE_FILE: str = "wardrobe.json"
OUTFITS_FILE: str = "saved_outfits.json"
DATA_DIR_NAME: str = "data"
# Cap Cartesian outfit enumeration to keep UI responsive
MAX_ENUMERATED_OUTFITS: int = 60
# Default / max ideas for multi-generation
DEFAULT_MULTI_OUTFIT_COUNT: int = 3
MAX_MULTI_OUTFIT_COUNT: int = 12

# ── CLIP candidate labels ────────────────────────────────────────────────────
CLIP_CATEGORY_LABELS: List[str] = [
    "t-shirt", "shirt", "blouse", "sweater", "hoodie", "jacket", "blazer", "coat",
    "jeans", "trousers", "shorts", "skirt", "dress", "jumpsuit",
    "sneakers", "boots", "heels", "sandals", "loafers", "trainers",
    "handbag", "backpack", "belt", "scarf", "hat", "sunglasses", "watch",
]

CLIP_COLOUR_LABELS: List[str] = [
    "white", "black", "grey", "navy", "blue", "light blue", "red",
    "burgundy", "green", "olive", "beige", "camel", "brown", "pink", "purple",
    "yellow", "orange", "cream", "multicolour",
]

CLIP_STYLE_LABELS: List[str] = [
    "casual", "formal", "smart casual", "sporty", "bohemian", "minimalist",
    "streetwear", "vintage", "preppy", "edgy", "romantic", "business",
]

CLIP_SEASON_LABELS: List[str] = [
    "Spring", "Summer", "Autumn", "Winter", "All Season",
]

CLIP_SEASON_PROMPTS: List[str] = [
    "a lightweight summer garment",
    "a heavy winter coat or warm garment",
    "a spring or autumn transitional garment",
    "an all season versatile garment",
]

CATEGORY_MAP: Dict[str, str] = {
    "t-shirt": "Tops",
    "shirt": "Tops",
    "blouse": "Tops",
    "sweater": "Tops",
    "hoodie": "Tops",
    "jeans": "Bottoms",
    "trousers": "Bottoms",
    "shorts": "Bottoms",
    "skirt": "Bottoms",
    "dress": "Dresses",
    "jumpsuit": "Dresses",
    "jacket": "Outerwear",
    "blazer": "Outerwear",
    "coat": "Outerwear",
    "sneakers": "Shoes",
    "boots": "Shoes",
    "heels": "Shoes",
    "sandals": "Shoes",
    "loafers": "Shoes",
    "trainers": "Shoes",
    "handbag": "Bags",
    "backpack": "Bags",
    "belt": "Accessories",
    "scarf": "Accessories",
    "hat": "Accessories",
    "sunglasses": "Accessories",
    "watch": "Accessories",
}

# ── Mock inspiration (Unsplash) ───────────────────────────────────────────
INSPIRATION: List[Dict[str, Any]] = [
    {"id": "in1", "title": "Minimal Layers", "url": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=400&q=80"},
    {"id": "in2", "title": "Street Edge", "url": "https://images.unsplash.com/photo-1515886657613-9f3515b0c78f?w=400&q=80"},
    {"id": "in3", "title": "Office Polish", "url": "https://images.unsplash.com/photo-1490481651871-ab68de25d43d?w=400&q=80"},
    {"id": "in4", "title": "Weekend Ease", "url": "https://images.unsplash.com/photo-1469334031218-e382a71b716b?w=400&q=80"},
    {"id": "in5", "title": "Evening Glow", "url": "https://images.unsplash.com/photo-1595777457583-95e059d581b8?w=400&q=80"},
    {"id": "in6", "title": "Coastal Breeze", "url": "https://images.unsplash.com/photo-1509631179647-0177331693ae?w=400&q=80"},
]

# ── Mock product recommendations ───────────────────────────────────────────
PRODUCT_RECS: List[Dict[str, Any]] = [
    {"id": "p1", "name": "Linen Blend Shirt", "brand": "Maison Linen", "price": "$89", "category": "Tops"},
    {"id": "p2", "name": "Tailored Trousers", "brand": "Atelier Noir", "price": "$145", "category": "Bottoms"},
    {"id": "p3", "name": "Leather Loafers", "brand": "Solecraft", "price": "$198", "category": "Shoes"},
    {"id": "p4", "name": "Structured Tote", "brand": "Cuir Paris", "price": "$220", "category": "Bags"},
    {"id": "p5", "name": "Merino Crewneck", "brand": "North Fold", "price": "$72", "category": "Tops"},
    {"id": "p6", "name": "Wide-Leg Denim", "brand": "Blue Hour", "price": "$118", "category": "Bottoms"},
    {"id": "p7", "name": "Silk Scarf", "brand": "Lumière", "price": "$65", "category": "Accessories"},
    {"id": "p8", "name": "Minimal Sneakers", "brand": "Step Zero", "price": "$135", "category": "Shoes"},
]

# ── Shared font import (prepended to each theme) ───────────────────────────
_FONT_IMPORT: str = """
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,600;1,400&family=DM+Sans:ital,opsz,wght@0,9..40,400;0,9..40,500;0,9..40,600;1,9..40,400&display=swap');
"""

# ── Dark theme: higher-contrast text for readability ───────────────────────
THEME_CSS_DARK: str = _FONT_IMPORT + """
html, body, [class*="css"]  {
  font-family: 'DM Sans', sans-serif !important;
}
h1, h2, h3, h4, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4 {
  font-family: 'Cormorant Garamond', serif !important;
  color: #faf7f2 !important;
}
.stApp {
  background-color: #0d0d0d !important;
  color: #f2ebe3 !important;
}
.stMarkdown, .stMarkdown p, .stMarkdown li, .stMarkdown span {
  color: #ebe4d9 !important;
}
[data-testid="stCaptionContainer"] p, [data-testid="stCaptionContainer"] span, .stCaption {
  color: #cfc6ba !important;
}
[data-testid="stHeader"] { background-color: #0d0d0d !important; }
[data-testid="stToolbar"] { display: none; }
.block-container { padding-top: 1.5rem !important; max-width: 1200px !important; }
.stTabs [data-baseweb="tab-list"] {
  gap: 8px;
  background-color: #1a1a1a;
  border-radius: 24px;
  padding: 6px;
  border: 1px solid rgba(255,255,255,0.1);
}
.stTabs [data-baseweb="tab"] {
  border-radius: 20px !important;
  color: #c4bdb4 !important;
  font-weight: 500;
}
.stTabs [aria-selected="true"] {
  background: linear-gradient(135deg, #2a2419, #1a1a1a) !important;
  color: #f0c88c !important;
  border: 1px solid rgba(212,165,116,0.45) !important;
}
div[data-testid="stVerticalBlock"] > div:has(> label) label {
  color: #f2ebe3 !important;
}
.stButton > button {
  background: linear-gradient(135deg, #3d3428, #2a2419) !important;
  color: #f0c88c !important;
  border: 1px solid rgba(212,165,116,0.45) !important;
  border-radius: 24px !important;
  font-weight: 600 !important;
}
.stButton > button:hover {
  border-color: #f0c88c !important;
  box-shadow: 0 0 20px rgba(212,165,116,0.2);
}
[data-testid="stFileUploader"] section {
  border: 1px dashed rgba(212,165,116,0.45) !important;
  border-radius: 16px !important;
  background: linear-gradient(180deg, #252018 0%, #1a1a1a 100%) !important;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
  color: #e8e0d6 !important;
}
[data-testid="stFileUploader"] section:hover {
  border-color: rgba(240,200,140,0.65) !important;
  box-shadow: 0 0 0 1px rgba(212,165,116,0.15);
}
.wardrobe-upload-panel { margin-bottom: 1.25rem; }
.section-label {
  font-size: 11px;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: #c9c2b8 !important;
  margin: 0 0 0.5rem 0;
  font-weight: 600;
}
.empty-wardrobe {
  border: 1px solid rgba(255,255,255,0.12);
  border-radius: 16px;
  background: #1a1a1a;
  padding: 2rem 1.5rem;
  text-align: center;
  color: #f2ebe3;
}
.empty-wardrobe p { margin: 0.35rem 0; color: #d0c8be !important; }
.empty-wardrobe strong { color: #f0c88c; }
.wc-card {
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.wc-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 12px 32px rgba(0,0,0,0.5);
}
div.row-widget.stRadio > div { flex-wrap: wrap; gap: 6px !important; }
div.row-widget.stRadio > div label {
  background: #1a1a1a !important;
  border: 1px solid rgba(255,255,255,0.12) !important;
  border-radius: 24px !important;
  padding: 6px 14px !important;
  margin: 2px !important;
  color: #e2dcd4 !important;
}
div.row-widget.stRadio > div label:has(input:checked) {
  border-color: rgba(240,200,140,0.55) !important;
  color: #f0c88c !important;
}
.stProgress > div > div > div > div {
  background: linear-gradient(90deg, #8b6914, #f0c88c) !important;
}
[data-testid="stMetricValue"] { color: #f0c88c !important; }
[data-testid="stMetricLabel"] { color: #c4bdb4 !important; }
.stSelectbox div[data-baseweb="select"] > div {
  background-color: #1a1a1a !important;
  border-color: rgba(255,255,255,0.12) !important;
  border-radius: 16px !important;
  color: #f2ebe3 !important;
}
.stTextInput input, .stTextArea textarea {
  background-color: #1a1a1a !important;
  border: 1px solid rgba(255,255,255,0.12) !important;
  border-radius: 16px !important;
  color: #f2ebe3 !important;
}
[data-testid="stExpander"] {
  border: 1px solid rgba(255,255,255,0.12) !important;
  border-radius: 16px !important;
  background: #1a1a1a !important;
  color: #ebe4d9 !important;
}
hr { border-color: rgba(255,255,255,0.12) !important; }
[data-testid="stSidebar"] {
  background-color: #141414 !important;
}
[data-testid="stSidebar"] .stMarkdown { color: #e8e0d6 !important; }
"""

# ── Light theme ────────────────────────────────────────────────────────────
THEME_CSS_LIGHT: str = _FONT_IMPORT + """
html, body, [class*="css"]  {
  font-family: 'DM Sans', sans-serif !important;
}
h1, h2, h3, h4, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4 {
  font-family: 'Cormorant Garamond', serif !important;
  color: #1c1814 !important;
}
.stApp {
  background-color: #f5f1eb !important;
  color: #2c2620 !important;
}
.stMarkdown, .stMarkdown p, .stMarkdown li, .stMarkdown span {
  color: #3d3630 !important;
}
[data-testid="stCaptionContainer"] p, [data-testid="stCaptionContainer"] span, .stCaption {
  color: #5c534c !important;
}
[data-testid="stHeader"] { background-color: #f5f1eb !important; }
[data-testid="stToolbar"] { display: none; }
.block-container { padding-top: 1.5rem !important; max-width: 1200px !important; }
.stTabs [data-baseweb="tab-list"] {
  gap: 8px;
  background-color: #ffffff;
  border-radius: 24px;
  padding: 6px;
  border: 1px solid rgba(0,0,0,0.08);
  box-shadow: 0 1px 3px rgba(0,0,0,0.06);
}
.stTabs [data-baseweb="tab"] {
  border-radius: 20px !important;
  color: #6b635c !important;
  font-weight: 500;
}
.stTabs [aria-selected="true"] {
  background: linear-gradient(135deg, #faf6f0, #fffefb) !important;
  color: #8b5a2b !important;
  border: 1px solid rgba(139,90,43,0.25) !important;
}
div[data-testid="stVerticalBlock"] > div:has(> label) label {
  color: #1c1814 !important;
}
.stButton > button {
  background: linear-gradient(135deg, #faf6f0, #f0ebe3) !important;
  color: #6b4513 !important;
  border: 1px solid rgba(139,90,43,0.35) !important;
  border-radius: 24px !important;
  font-weight: 600 !important;
}
.stButton > button:hover {
  border-color: #8b5a2b !important;
  box-shadow: 0 4px 16px rgba(139,90,43,0.12);
}
[data-testid="stFileUploader"] section {
  border: 1px dashed rgba(139,90,43,0.35) !important;
  border-radius: 16px !important;
  background: #ffffff !important;
  color: #3d3630 !important;
}
[data-testid="stFileUploader"] section:hover {
  border-color: rgba(139,90,43,0.5) !important;
}
.wardrobe-upload-panel { margin-bottom: 1.25rem; }
.section-label {
  font-size: 11px;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: #6b635c !important;
  margin: 0 0 0.5rem 0;
  font-weight: 600;
}
.empty-wardrobe {
  border: 1px solid rgba(0,0,0,0.08);
  border-radius: 16px;
  background: #ffffff;
  padding: 2rem 1.5rem;
  text-align: center;
  color: #1c1814;
  box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}
.empty-wardrobe p { margin: 0.35rem 0; color: #5c534c !important; }
.empty-wardrobe strong { color: #8b5a2b; }
.wc-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0,0,0,0.1);
}
div.row-widget.stRadio > div { flex-wrap: wrap; gap: 6px !important; }
div.row-widget.stRadio > div label {
  background: #ffffff !important;
  border: 1px solid rgba(0,0,0,0.1) !important;
  border-radius: 24px !important;
  padding: 6px 14px !important;
  margin: 2px !important;
  color: #3d3630 !important;
}
div.row-widget.stRadio > div label:has(input:checked) {
  border-color: rgba(139,90,43,0.45) !important;
  color: #8b5a2b !important;
  background: #faf6f0 !important;
}
.stProgress > div > div > div > div {
  background: linear-gradient(90deg, #8b5a2b, #c9a227) !important;
}
[data-testid="stMetricValue"] { color: #8b5a2b !important; }
[data-testid="stMetricLabel"] { color: #5c534c !important; }
.stSelectbox div[data-baseweb="select"] > div {
  background-color: #ffffff !important;
  border-color: rgba(0,0,0,0.1) !important;
  border-radius: 16px !important;
  color: #1c1814 !important;
}
.stTextInput input, .stTextArea textarea {
  background-color: #ffffff !important;
  border: 1px solid rgba(0,0,0,0.1) !important;
  border-radius: 16px !important;
  color: #1c1814 !important;
}
[data-testid="stExpander"] {
  border: 1px solid rgba(0,0,0,0.08) !important;
  border-radius: 16px !important;
  background: #ffffff !important;
}
hr { border-color: rgba(0,0,0,0.08) !important; }
[data-testid="stSidebar"] {
  background-color: #faf8f5 !important;
  border-right: 1px solid rgba(0,0,0,0.06) !important;
}
[data-testid="stSidebar"] .stMarkdown { color: #3d3630 !important; }
"""


def theme_css(theme: str) -> str:
    """Return full Streamlit override CSS for ``dark`` or ``light``."""
    t = (theme or "dark").lower()
    if t == "light":
        return THEME_CSS_LIGHT
    return THEME_CSS_DARK


def hero_markdown(theme: str) -> str:
    """App title block for dark or light theme."""
    t = (theme or "dark").lower()
    if t == "light":
        return """
        <div class="app-hero">
          <h1 style="font-family:'Cormorant Garamond',serif;font-size:2.4rem;margin:0 0 0.25rem 0;color:#1c1814;">
            Wardrobe CLIP
          </h1>
          <p style="margin:0;color:#5c534c;font-size:0.95rem;max-width:36rem;">
            Local CLIP vision · Optional Ollama (Llama 3.2) · No paid APIs
          </p>
          <div style="height:3px;width:120px;margin-top:14px;border-radius:2px;
            background:linear-gradient(90deg,#8b5a2b,transparent);opacity:0.9;"></div>
        </div>
        """
    return """
        <div class="app-hero">
          <h1 style="font-family:'Cormorant Garamond',serif;font-size:2.4rem;margin:0 0 0.25rem 0;
            background:linear-gradient(120deg,#faf7f2 0%,#f0c88c 50%,#e8d4b8 100%);
            -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;">
            Wardrobe CLIP
          </h1>
          <p style="margin:0;color:#d4cdc4;font-size:0.95rem;max-width:36rem;">
            Local CLIP vision · Optional Ollama (Llama 3.2) · No paid APIs
          </p>
          <div style="height:3px;width:120px;margin-top:14px;border-radius:2px;
            background:linear-gradient(90deg,#f0c88c,transparent);opacity:0.9;"></div>
        </div>
        """


# Backwards compatibility
CUSTOM_CSS: str = THEME_CSS_DARK
