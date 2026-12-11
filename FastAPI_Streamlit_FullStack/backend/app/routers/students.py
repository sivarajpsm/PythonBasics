from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app import schemas
from backend.app.services import student_service

router = APIRouter(prefix="/students", tags=["Students"])

@router.get("")
def list_students(search: str | None = Query(default=None, max_length=30), db: Session = Depends(get_db)):
    return student_service.list_students(db, search)

@router.get("/{student_id}")
def get_student(student_id: int, db: Session = Depends(get_db)):
    return student_service.get_student(db, student_id)

@router.post("", status_code=status.HTTP_201_CREATED)
def create_student(payload: schemas.StudentCreate, db: Session = Depends(get_db)):
    return student_service.create_student(db, payload)

@router.put("/{student_id}")
def replace_student(student_id: int, payload: schemas.StudentCreate, db: Session = Depends(get_db)):
    return student_service.update_student(db, student_id, schemas.StudentUpdate(name=payload.name, mark=payload.mark))

@router.patch("/{student_id}")
def patch_student(student_id: int, payload: schemas.StudentUpdate, db: Session = Depends(get_db)):
    return student_service.update_student(db, student_id, payload)

@router.delete("/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db)):
    return student_service.delete_student(db, student_id)
