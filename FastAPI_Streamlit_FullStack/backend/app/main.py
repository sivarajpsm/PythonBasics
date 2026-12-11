from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.database import Base, engine
from backend.app.routers.students import router as students_router
from backend.app.routers.statistics import router as statistics_router

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Student Grade Management API", version="1.0.0",
              description="Student CRUD, grade calculation, and class statistics.")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(students_router, prefix="/api")
app.include_router(statistics_router, prefix="/api")

@app.get("/")
def root():
    return {"message": "Student Grade Management API", "docs": "/docs"}

@app.get("/health")
def health():
    return {"status": "healthy"}
