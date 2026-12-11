"""SQLAlchemy engine, session factory, and FastAPI database dependency."""
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import DATABASE_URL


class Base(DeclarativeBase):
    """Base class shared by all SQLAlchemy ORM entities."""
    pass


# The engine manages database connectivity and is shared by the application.
engine = create_engine(
    DATABASE_URL,
    # SQLite's default thread check is disabled for this web-app example.
    connect_args={"check_same_thread": False},
)

# SessionLocal is a factory; each request gets its own Session instance.
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db():
    """Yield one database session to a request and always close it afterward.

    FastAPI invokes this generator through Depends(get_db). The finally block
    runs after the request, including when endpoint processing raises an error.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_db_tables():
    """Create any missing tables registered in Base metadata.

    Importing app.db.base ensures the Task model is registered before create_all.
    This is convenient for learning; use migrations for evolving production schemas.
    """
    from app.db import base  # noqa: F401

    Base.metadata.create_all(bind=engine)
