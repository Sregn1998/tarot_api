from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models import Base

# SQLite для прототипа
engine = create_engine("sqlite:///./tarot.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()