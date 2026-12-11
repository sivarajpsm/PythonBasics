"""Reusable FastAPI dependency declarations.

The current endpoints use the explicit `db: Session = Depends(get_db)` syntax
for clarity. This alias demonstrates the alternative Annotated pattern.
"""
from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.session import get_db

# Annotated combines the Python type with FastAPI's dependency metadata.
DbSession = Annotated[Session, Depends(get_db)]
