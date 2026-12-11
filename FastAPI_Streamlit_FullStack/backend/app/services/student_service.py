from fastapi import HTTPException
from sqlalchemy.orm import Session
from backend.app import models, schemas
from backend.app.services.grade_service import get_grade

def serialize(student):
    return {"id": student.id, "name": student.name, "mark": student.mark,
            "grade": get_grade(student.mark)}

def list_students(db: Session, search=None):
    query = db.query(models.Student)
    if search:
        query = query.filter(models.Student.name.ilike(f"%{search.strip()}%"))
    return [serialize(x) for x in query.order_by(models.Student.id).all()]

def get_student(db: Session, student_id: int):
    item = db.query(models.Student).filter_by(id=student_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Student not found.")
    return serialize(item)

def create_student(db: Session, payload: schemas.StudentCreate):
    item = models.Student(name=payload.name, mark=payload.mark)
    db.add(item)
    db.commit()
    db.refresh(item)
    return serialize(item)

def update_student(db: Session, student_id: int, payload: schemas.StudentUpdate):
    item = db.query(models.Student).filter_by(id=student_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Student not found.")
    for key, value in payload.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(item, key, value)
    db.commit()
    db.refresh(item)
    return serialize(item)

def delete_student(db: Session, student_id: int):
    item = db.query(models.Student).filter_by(id=student_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Student not found.")
    db.delete(item)
    db.commit()
    return {"message": f"Student {student_id} deleted successfully."}

def statistics(db: Session):
    marks = [x.mark for x in db.query(models.Student).all()]
    if not marks:
        return {"student_count": 0, "average": 0, "highest": None, "lowest": None}
    return {"student_count": len(marks), "average": round(sum(marks)/len(marks), 2),
            "highest": max(marks), "lowest": min(marks)}
