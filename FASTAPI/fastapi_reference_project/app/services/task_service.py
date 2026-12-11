"""Application service containing task business and persistence operations.

Keeping SQLAlchemy operations here leaves route functions focused on HTTP
request/response behavior and makes the code easier to test and extend.
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate


class TaskService:
    """Provide CRUD operations for Task entities."""

    @staticmethod
    def create(db: Session, payload: TaskCreate) -> Task:
        """Insert a new task, commit it, refresh generated values, and return it."""
        # Convert the validated Pydantic request model into constructor keyword values.
        task = Task(**payload.model_dump())
        db.add(task)       # Stage the new ORM object in the current session.
        db.commit()        # Persist the transaction to SQLite.
        db.refresh(task)   # Reload generated fields such as the primary key.
        return task

    @staticmethod
    def list(
        db: Session, *, skip: int, limit: int,
        completed: bool | None, search: str | None
    ) -> list[Task]:
        """Return tasks with pagination and optional completion/title filters."""
        # Build a SQL statement first; optional where clauses are added below.
        stmt = select(Task).order_by(Task.id).offset(skip).limit(limit)
        if completed is not None:
            stmt = stmt.where(Task.completed == completed)
        if search:
            # LIKE pattern search; ilike provides case-insensitive matching where supported.
            stmt = stmt.where(Task.title.ilike(f"%{search}%"))
        return list(db.scalars(stmt).all())

    @staticmethod
    def get(db: Session, task_id: int) -> Task | None:
        """Find one task by primary key; return None when it is absent."""
        return db.get(Task, task_id)

    @staticmethod
    def replace(db: Session, task_id: int, payload: TaskCreate) -> Task | None:
        """Replace every editable field on an existing task (PUT semantics)."""
        task = db.get(Task, task_id)
        if task is None:
            return None

        # PUT is a full replacement, so assign every field from the request model.
        for key, value in payload.model_dump().items():
            setattr(task, key, value)

        db.commit()
        db.refresh(task)
        return task

    @staticmethod
    def update(db: Session, task_id: int, payload: TaskUpdate) -> Task | None:
        """Update only explicitly supplied fields (PATCH semantics)."""
        task = db.get(Task, task_id)
        if task is None:
            return None

        # exclude_unset avoids overwriting fields the client did not include.
        changes = payload.model_dump(exclude_unset=True)
        for key, value in changes.items():
            setattr(task, key, value)

        db.commit()
        db.refresh(task)
        return task

    @staticmethod
    def delete(db: Session, task_id: int) -> bool:
        """Delete a task; return False if no matching task exists."""
        task = db.get(Task, task_id)
        if task is None:
            return False

        db.delete(task)
        db.commit()
        return True
