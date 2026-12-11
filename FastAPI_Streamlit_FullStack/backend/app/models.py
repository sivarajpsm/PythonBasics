from sqlalchemy import Column, Integer, String
from backend.app.database import Base

class Student(Base):
    """SQLAlchemy entity mapped to the students table."""
    __tablename__ = "students"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(30), nullable=False, index=True)
    mark = Column(Integer, nullable=False)
