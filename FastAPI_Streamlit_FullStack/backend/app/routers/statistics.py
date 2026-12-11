from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.services.student_service import statistics

router = APIRouter(prefix="/statistics", tags=["Statistics"])

@router.get("")
def get_statistics(db: Session = Depends(get_db)):
    return statistics(db)
