# backend/database.py

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
import os
from dotenv import load_dotenv
from .models import Base  # <-- Import Base from models.py

load_dotenv()

# ---------------- Database URL ----------------
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./auditor.db")

# ---------------- Engine Setup ----------------
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
)

# ---------------- Session Local ----------------
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ---------------- Init DB ----------------
def init_db():
    """
    Initialize the database and create all tables from models.py.
    """
    Base.metadata.create_all(bind=engine)
    print("✅ Database initialized successfully")

# ---------------- DB Dependency ----------------
def get_db() -> Session:
    """
    Provides a database session for FastAPI dependency injection.
    Usage:
        db: Session = Depends(get_db)
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------------- Helper Functions ----------------
def reset_db():
    """
    Drops all tables and recreates them. Useful for development/testing.
    WARNING: This deletes all existing data!
    """
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    print("⚠️ Database reset successfully")

def recreate_db():
    """
    Shortcut to ensure DB exists and all tables are created.
    """
    init_db()

# ---------------- Test Connection ----------------
def test_connection():
    """
    Test if the database connection is working.
    """
    try:
        with engine.connect() as conn:
            conn.execute("SELECT 1")
        print("✅ Database connection successful")
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
