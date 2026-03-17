"""Feature extraction and attribute prediction for clothing items."""
import json
import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import torch
import torch.nn as nn
from torchvision import models
from torchvision.models import ResNet18_Weights

from src.image_processing import preprocess_for_model, load_image_from_bytes, DEFAULT_SIZE

# Canonical categories for the app (sidebar: Shoes, Dresses, Tops, Bottoms, Jackets, Bags, Accessories)
CATEGORIES = ["tshirt", "tops", "bottoms", "shoes", "bags", "dresses", "jackets", "accessories"]

# ResNet head still uses these for compatibility with existing checkpoints
CLOTHING_TYPES = [
    "shirt", "t-shirt", "blouse", "pants", "jeans", "shorts",
    "dress", "skirt", "jacket", "blazer", "coat", "sweater",
    "shoes", "sneakers", "boots", "accessory"
]

# Map ResNet type output -> canonical category
TYPE_TO_CATEGORY: Dict[str, str] = {
    "t-shirt": "tshirt",
    "shirt": "tops",
    "blouse": "tops",
    "sweater": "tops",
    "dress": "dresses",
    "jacket": "jackets",
    "blazer": "jackets",
    "coat": "jackets",
    "pants": "bottoms",
    "jeans": "bottoms",
    "shorts": "bottoms",
    "skirt": "bottoms",
    "shoes": "shoes",
    "sneakers": "shoes",
    "boots": "shoes",
    "accessory": "accessories",
}
for _t in CLOTHING_TYPES:
    if _t not in TYPE_TO_CATEGORY:
        TYPE_TO_CATEGORY[_t] = "tops"  # default

COLORS = [
    "black", "white", "gray", "navy", "blue", "red", "green",
    "yellow", "brown", "beige", "pink", "orange", "purple", "multicolor"
]
PATTERNS = ["solid", "striped", "plaid", "floral", "graphic", "denim", "other"]
SEASONS = ["spring", "summer", "fall", "winter", "all"]
STYLES = ["casual", "formal", "sporty", "business", "party", "streetwear"]


def _caption_image_with_blip(image_bytes: bytes, device: str) -> Optional[str]:
    """Use BLIP to generate a short clothing description from the image."""
    try:
        from transformers import pipeline
        from PIL import Image
        import io
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        pipe = pipeline(
            "image-to-text",
            model="Salesforce/blip-image-captioning-base",
            device=0 if device == "cuda" else -1,
        )
        out = pipe(image, max_new_tokens=30)
        if out and isinstance(out, list) and len(out) > 0:
            text = out[0].get("generated_text", "").strip()
            if text:
                text = re.sub(r"^a photo of\s*", "", text, flags=re.I)
                text = re.sub(r"^a\s+", "", text)
                return text[:200] if len(text) > 200 else text
    except Exception:
        pass
    return None


def _category_from_type(type_label: str) -> str:
    """Map a type label (e.g. from ResNet) to canonical category."""
    return TYPE_TO_CATEGORY.get(type_label.lower().strip(), "tops")


class ClothingAttributeModel(nn.Module):
    """
    Multi-head model: shared ResNet backbone + heads for type, color, pattern, season, style.
    """

    def __init__(
        self,
        num_types: int = len(CLOTHING_TYPES),
        num_colors: int = len(COLORS),
        num_patterns: int = len(PATTERNS),
        num_seasons: int = len(SEASONS),
        num_styles: int = len(STYLES),
        embedding_dim: int = 512,
    ):
        super().__init__()
        self.backbone = models.resnet18(weights=ResNet18_Weights.IMAGENET1K_V1)
        self.backbone.fc = nn.Identity()
        feat_dim = 512

        self.fc_type = nn.Linear(feat_dim, num_types)
        self.fc_color = nn.Linear(feat_dim, num_colors)
        self.fc_pattern = nn.Linear(feat_dim, num_patterns)
        self.fc_season = nn.Linear(feat_dim, num_seasons)
        self.fc_style = nn.Linear(feat_dim, num_styles)
        self.embedding_dim = feat_dim

    def forward(self, x: torch.Tensor) -> Dict[str, torch.Tensor]:
        features = self.backbone(x)
        return {
            "embedding": features,
            "type_logits": self.fc_type(features),
            "color_logits": self.fc_color(features),
            "pattern_logits": self.fc_pattern(features),
            "season_logits": self.fc_season(features),
            "style_logits": self.fc_style(features),
        }


class FeatureExtractor:
    """
    Loads clothing attribute model and runs inference to get attributes + embedding.
    Uses BLIP for display name (deep image description) and maps type to canonical categories.
    """

    def __init__(
        self,
        model_path: Optional[str] = None,
        device: Optional[str] = None,
        label_lists: Optional[Dict[str, List[str]]] = None,
        use_blip: Optional[bool] = None,
    ):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.use_blip = use_blip if use_blip is not None else (os.getenv("USE_BLIP_NAMING", "1") == "1")
        self.label_lists = label_lists or {
            "type": CLOTHING_TYPES,
            "color": COLORS,
            "pattern": PATTERNS,
            "season": SEASONS,
            "style": STYLES,
        }
        self.model = ClothingAttributeModel(
            num_types=len(self.label_lists["type"]),
            num_colors=len(self.label_lists["color"]),
            num_patterns=len(self.label_lists["pattern"]),
            num_seasons=len(self.label_lists["season"]),
            num_styles=len(self.label_lists["style"]),
        )
        if model_path and Path(model_path).exists():
            state = torch.load(model_path, map_location=self.device)
            self.model.load_state_dict(state, strict=False)
        self.model.to(self.device)
        self.model.eval()

    def _logits_to_label(self, logits: torch.Tensor, key: str) -> str:
        idx = logits.argmax(dim=-1).item()
        return self.label_lists[key][idx]

    def predict_from_tensor(
        self, x: torch.Tensor, image_bytes_for_caption: Optional[bytes] = None
    ) -> Tuple[Dict[str, str], List[float]]:
        """
        x: (1, 3, H, W) tensor. Returns attributes dict (with clothing_type = canonical category, display_name from BLIP) and embedding list.
        """
        with torch.no_grad():
            out = self.model(x)
        type_label = self._logits_to_label(out["type_logits"], "type")
        category = _category_from_type(type_label)
        display_name: Optional[str] = None
        if self.use_blip and image_bytes_for_caption:
            display_name = _caption_image_with_blip(image_bytes_for_caption, self.device)
        if not display_name:
            color = self._logits_to_label(out["color_logits"], "color")
            display_name = f"{color} {type_label}"
        attrs = {
            "clothing_type": category,
            "display_name": display_name,
            "color": self._logits_to_label(out["color_logits"], "color"),
            "pattern": self._logits_to_label(out["pattern_logits"], "pattern"),
            "season": self._logits_to_label(out["season_logits"], "season"),
            "style": self._logits_to_label(out["style_logits"], "style"),
        }
        emb = out["embedding"].squeeze(0).cpu().tolist()
        return attrs, emb

    def predict_from_bytes(self, image_bytes: bytes) -> Tuple[Dict[str, str], List[float]]:
        """Run prediction from raw image bytes. Uses BLIP for display name."""
        from src.image_processing import preprocess_from_bytes
        x = preprocess_from_bytes(image_bytes, device=self.device)
        return self.predict_from_tensor(x, image_bytes_for_caption=image_bytes)

    def predict_from_path(self, image_path: str) -> Tuple[Dict[str, str], List[float]]:
        """Run prediction from file path."""
        from pathlib import Path
        from src.image_processing import load_image_from_path
        image = load_image_from_path(image_path)
        x = preprocess_for_model(image, device=self.device)
        path = Path(image_path)
        image_bytes = path.read_bytes() if path.exists() else None
        return self.predict_from_tensor(x, image_bytes_for_caption=image_bytes)


def embedding_to_json(embedding: List[float]) -> str:
    """Serialize embedding for DB storage."""
    return json.dumps(embedding)


def embedding_from_json(s: Optional[str]) -> Optional[List[float]]:
    """Deserialize embedding from DB."""
    if not s:
        return None
    return json.loads(s)
