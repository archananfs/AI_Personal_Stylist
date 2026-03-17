"""Pydantic schemas for API request/response."""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr


# ----- User -----
class UserBase(BaseModel):
    name: str
    email: EmailStr


class UserCreate(UserBase):
    password: str


class UserResponse(UserBase):
    id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ----- Clothing Item -----
# Canonical categories: tshirt, tops, bottoms, shoes, bags
class ClothingItemBase(BaseModel):
    clothing_type: str
    display_name: Optional[str] = None  # AI-generated name from image
    color: Optional[str] = None
    pattern: Optional[str] = None
    season: Optional[str] = None
    style: Optional[str] = None


class ClothingItemCreate(ClothingItemBase):
    image_url: str
    embedding_vector: Optional[List[float]] = None


class ClothingItemResponse(ClothingItemBase):
    id: int
    user_id: int
    image_url: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ----- Outfit -----
class OutfitItemRef(BaseModel):
    clothing_item_id: int


class OutfitBase(BaseModel):
    occasion: str
    name: Optional[str] = None


class OutfitCreate(OutfitBase):
    clothing_item_ids: List[int]


class OutfitResponse(OutfitBase):
    id: int
    user_id: int
    created_at: Optional[datetime] = None
    items: List[ClothingItemResponse] = []

    class Config:
        from_attributes = True


# ----- Recommendation -----
class GenerateOutfitRequest(BaseModel):
    occasion: Optional[str] = None  # casual, formal, work, etc.
    top_k: int = 5
    clothing_item_ids: Optional[List[int]] = None  # if set, only use these items; else use all


class OutfitSuggestion(BaseModel):
    items: List[ClothingItemResponse]
    score: float
    occasion: Optional[str] = None
    reason: Optional[str] = None


class GenerateOutfitResponse(BaseModel):
    suggestions: List[OutfitSuggestion]
