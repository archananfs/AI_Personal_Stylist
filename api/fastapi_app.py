"""FastAPI application and route definitions."""
import os
import uuid
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session, joinedload

from api.database import get_db, init_db
from api import models, schemas
from api.auth import get_password_hash, create_access_token, get_current_user_id, verify_password
from api.schemas import (
    UserCreate,
    UserResponse,
    ClothingItemResponse,
    OutfitResponse,
    GenerateOutfitRequest,
    GenerateOutfitResponse,
    OutfitSuggestion,
    OutfitCreate,
)
from src.feature_extraction import FeatureExtractor, embedding_to_json
from src.recommendation_engine import hybrid_recommend

# ----- App -----
app = FastAPI(
    title="AI Personal Stylist API",
    description="Wardrobe outfit recommendation system",
    version="1.0.0",
)
# When credentials are used, browsers require an explicit origin (not "*")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8501",
        "http://127.0.0.1:8501",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "./uploads"))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Lazy-loaded feature extractor (heavy model)
_extractor: Optional[FeatureExtractor] = None


def get_extractor() -> FeatureExtractor:
    global _extractor
    if _extractor is None:
        model_path = os.getenv("CLOTHING_MODEL_PATH", "")
        _extractor = FeatureExtractor(model_path=model_path or None)
    return _extractor


# ----- Auth routes (simplified: register + token) -----
@app.post("/register", response_model=UserResponse)
def register(user: UserCreate, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")
    db_user = models.User(
        name=user.name,
        email=user.email,
        password_hash=get_password_hash(user.password),
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


@app.post("/token")
def login(email: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == email).first()
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_access_token(data={"sub": str(user.id)})
    return {"access_token": token, "token_type": "bearer"}


# ----- Clothing upload -----
@app.post("/upload-clothing", response_model=ClothingItemResponse)
async def upload_clothing(
    file: UploadFile = File(...),
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")
    contents = await file.read()
    extractor = get_extractor()
    attrs, embedding = extractor.predict_from_bytes(contents)
    ext = Path(file.filename or "img").suffix or ".jpg"
    filename = f"{uuid.uuid4().hex}{ext}"
    filepath = UPLOAD_DIR / filename
    filepath.write_bytes(contents)
    image_url = f"/uploads/{filename}"
    item = models.ClothingItem(
        user_id=user_id,
        image_url=image_url,
        clothing_type=attrs["clothing_type"],
        display_name=attrs.get("display_name"),
        color=attrs["color"],
        pattern=attrs["pattern"],
        season=attrs["season"],
        style=attrs["style"],
        embedding_vector=embedding_to_json(embedding),
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


# Serve uploaded files
from fastapi.staticfiles import StaticFiles
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")


# ----- Wardrobe -----
@app.get("/wardrobe", response_model=List[ClothingItemResponse])
def get_wardrobe(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    items = db.query(models.ClothingItem).filter(models.ClothingItem.user_id == user_id).all()
    return items


@app.delete("/wardrobe/{item_id}", status_code=204)
def delete_wardrobe_item(
    item_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    item = (
        db.query(models.ClothingItem)
        .filter(models.ClothingItem.id == item_id, models.ClothingItem.user_id == user_id)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    db.delete(item)
    db.commit()
    return None


# ----- Generate outfit -----
@app.post("/generate-outfit", response_model=GenerateOutfitResponse)
def generate_outfit(
    body: GenerateOutfitRequest,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    items = (
        db.query(models.ClothingItem)
        .filter(models.ClothingItem.user_id == user_id)
        .all()
    )
    if body.clothing_item_ids is not None and len(body.clothing_item_ids) > 0:
        allowed_ids = {i.id for i in items}
        requested = set(body.clothing_item_ids)
        if not requested.issubset(allowed_ids):
            raise HTTPException(status_code=400, detail="Some selected items are not in your wardrobe")
        items = [i for i in items if i.id in requested]
    if len(items) < 2:
        raise HTTPException(status_code=400, detail="Add at least 2 clothing items to generate outfits")
    item_dicts = [
        {
            "id": i.id,
            "clothing_type": i.clothing_type,
            "color": i.color,
            "pattern": i.pattern,
            "season": i.season,
            "style": i.style,
            "embedding_vector": i.embedding_vector,
            "image_url": i.image_url,
            "user_id": i.user_id,
            "created_at": i.created_at,
        }
        for i in items
    ]
    suggestions = hybrid_recommend(
        item_dicts,
        occasion=body.occasion,
        top_k=body.top_k,
        use_ml=True,
    )
    # Map back to ORM for response
    id_to_item = {i.id: i for i in items}
    result = []
    for outfit_items, score, occ_name in suggestions:
        try:
            response_items = []
            for it in outfit_items:
                item_id = it.get("id")
                if item_id in id_to_item:
                    response_items.append(schemas.ClothingItemResponse.model_validate(id_to_item[item_id]))
            if response_items:
                result.append(
                    OutfitSuggestion(
                        items=response_items,
                        score=round(score, 2),
                        occasion=occ_name,
                        reason="Rule-based + embedding similarity",
                    )
                )
        except Exception:
            continue
    return GenerateOutfitResponse(suggestions=result)


# ----- Outfits (saved) -----
@app.get("/outfits", response_model=List[OutfitResponse])
def get_outfits(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    outfits = (
        db.query(models.Outfit)
        .filter(models.Outfit.user_id == user_id)
        .options(joinedload(models.Outfit.items))
        .all()
    )
    return outfits


@app.post("/save-outfit", response_model=OutfitResponse)
def save_outfit(
    body: OutfitCreate,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    # Verify all item IDs belong to user
    items = (
        db.query(models.ClothingItem)
        .filter(
            models.ClothingItem.id.in_(body.clothing_item_ids),
            models.ClothingItem.user_id == user_id,
        )
        .all()
    )
    if len(items) != len(body.clothing_item_ids):
        raise HTTPException(status_code=400, detail="Some clothing items not found or not yours")
    outfit = models.Outfit(
        user_id=user_id,
        occasion=body.occasion,
        name=body.name,
    )
    db.add(outfit)
    db.commit()
    db.refresh(outfit)
    for item in items:
        outfit.items.append(item)
    db.commit()
    db.refresh(outfit)
    return outfit


# ----- Health -----
@app.get("/health")
def health():
    return {"status": "ok"}


@app.on_event("startup")
def startup():
    init_db()
