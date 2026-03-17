"""SQLAlchemy ORM models for AI Stylist."""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Table, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from api.database import Base

# Association table for outfit <-> clothing_items many-to-many
outfit_items_table = Table(
    "outfit_items",
    Base.metadata,
    Column("outfit_id", Integer, ForeignKey("outfits.id", ondelete="CASCADE"), primary_key=True),
    Column("clothing_item_id", Integer, ForeignKey("clothing_items.id", ondelete="CASCADE"), primary_key=True),
)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    clothing_items = relationship("ClothingItem", back_populates="user", cascade="all, delete-orphan")
    outfits = relationship("Outfit", back_populates="user", cascade="all, delete-orphan")


class ClothingItem(Base):
    __tablename__ = "clothing_items"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    image_url = Column(String(512), nullable=False)
    clothing_type = Column(String(64), nullable=False)  # canonical: tshirt, tops, bottoms, shoes, bags
    display_name = Column(String(255), nullable=True)   # AI-generated description from image (e.g. "red striped t-shirt")
    color = Column(String(64), nullable=True)
    pattern = Column(String(64), nullable=True)  # solid, striped, floral, etc.
    season = Column(String(32), nullable=True)   # spring, summer, fall, winter
    style = Column(String(64), nullable=True)  # casual, formal, sporty, etc.
    embedding_vector = Column(Text, nullable=True)  # JSON array of floats for pgvector/similarity
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="clothing_items")
    outfit_memberships = relationship(
        "Outfit",
        secondary=outfit_items_table,
        back_populates="items"
    )


class Outfit(Base):
    __tablename__ = "outfits"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    occasion = Column(String(128), nullable=False)  # casual, formal, work, party, etc.
    name = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="outfits")
    items = relationship(
        "ClothingItem",
        secondary=outfit_items_table,
        back_populates="outfit_memberships",
        cascade="all, delete"
    )
