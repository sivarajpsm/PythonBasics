"""Pydantic schemas defining the API's input and output contracts.

Schemas are separate from SQLAlchemy ORM models: they describe what the API
accepts and returns, not how the database stores the data.
"""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class TaskCreate(BaseModel):
    """Validate the complete editable task payload used by POST and PUT."""

    title: str = Field(min_length=1, max_length=120, examples=["Learn FastAPI"])
    description: str | None = Field(default=None, max_length=1000)
    # Priority 1 is highest and 5 is lowest; reject values outside this range.
    priority: int = Field(default=3, ge=1, le=5, description="1 is highest; 5 is lowest")
    completed: bool = False


class TaskUpdate(BaseModel):
    """Validate a partial task payload used by PATCH.

    All fields are optional so a client can submit only the properties to change.
    """

    title: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    priority: int | None = Field(default=None, ge=1, le=5)
    completed: bool | None = None


class TaskRead(BaseModel):
    """Define the public task representation returned to API clients."""

    # Allow Pydantic to read fields from SQLAlchemy object attributes.
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    priority: int
    completed: bool
    created_at: datetime
