# app/database.py

from collections.abc import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

class Base(DeclarativeBase):
    pass


DATABASE_URL = "sqlite:///./project.db"
engine = create_engine(DATABASE_URL, echo=False, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency that yields a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
def init_db() -> None:
    from app.models.user import User, UserRole
    from app.models.order import Order
    from app.security import hash_password
    from sqlalchemy import select

    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:
        if not db.scalar(select(User).where(User.phone == "admin")):
            db.add(User(
                phone="admin",
                full_name="Admin",
                hashed_password=hash_password("admin"),
                role=UserRole.ADMIN,
            ))
            db.commit()

    Base.metadata.create_all(bind=engine)