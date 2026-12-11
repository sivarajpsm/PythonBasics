"""HTTP route definitions for the Task resource.

Routes handle HTTP concerns (input binding, status codes, response contracts)
and delegate business/data operations to TaskService.
"""
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate
from app.services.task_service import TaskService

# A router groups related endpoints and applies a common URL prefix and Swagger tag.
router = APIRouter(prefix="/api/v1/tasks", tags=["Tasks"])


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate, db: Session = Depends(get_db)):
    """Create a task from the validated JSON request body.

    Args:
        payload: Request data validated against TaskCreate.
        db: Per-request SQLAlchemy session supplied by FastAPI dependency injection.

    Returns:
        The created task, serialized using the TaskRead response schema.
    """
    return TaskService.create(db, payload)


@router.get("", response_model=list[TaskRead])
def list_tasks(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    completed: bool | None = Query(None),
    search: str | None = Query(None, min_length=1, max_length=100),
    db: Session = Depends(get_db),
):
    """Return a paginated task collection with optional filters.

    Query parameters:
        skip: Number of records to skip.
        limit: Maximum number of records (1–100).
        completed: Optional completion-status filter.
        search: Optional case-insensitive title search.
    """
    return TaskService.list(
        db, skip=skip, limit=limit, completed=completed, search=search
    )


@router.get("/{task_id}", response_model=TaskRead)
def get_task(task_id: int, db: Session = Depends(get_db)):
    """Retrieve one task by its integer path parameter.

    Raises:
        HTTPException: 404 when no task exists with the supplied ID.
    """
    task = TaskService.get(db, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} was not found")
    return task


@router.put("/{task_id}", response_model=TaskRead)
def replace_task(task_id: int, payload: TaskCreate, db: Session = Depends(get_db)):
    """Replace all editable fields of an existing task.

    PUT expects the complete editable representation, unlike PATCH.
    Raises HTTP 404 if the task does not exist.
    """
    task = TaskService.replace(db, task_id, payload)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} was not found")
    return task


@router.patch("/{task_id}", response_model=TaskRead)
def update_task(task_id: int, payload: TaskUpdate, db: Session = Depends(get_db)):
    """Update only fields explicitly supplied in the request body.

    TaskUpdate makes each property optional; the service uses
    exclude_unset=True so omitted properties remain unchanged.
    """
    task = TaskService.update(db, task_id, payload)
    if task is None:
        raise HTTPException(status_code=404, detail=f"Task {task_id} was not found")
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    """Delete a task and return HTTP 204 with no response body.

    Raises:
        HTTPException: 404 when the task does not exist.
    """
    if not TaskService.delete(db, task_id):
        raise HTTPException(status_code=404, detail=f"Task {task_id} was not found")

    # A 204 response must not include a response body.
    return Response(status_code=status.HTTP_204_NO_CONTENT)
