"""Database configuration and session management."""
import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError(
        "DATABASE_URL is not set. Create a .env file with your MySQL connection string, e.g.:\n"
        "  DATABASE_URL=mysql+pymysql://USERNAME:PASSWORD@localhost:3306/ai_stylist\n"
        "Use the same username and password you use to connect to MySQL."
    )

# MySQL: use utf8mb4 for full Unicode and pool_pre_ping for connection health
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    connect_args={"charset": "utf8mb4"} if "mysql" in DATABASE_URL else {},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """Dependency for FastAPI to get DB session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all tables."""
    from api import models  # noqa: F401
    Base.metadata.create_all(bind=engine)
