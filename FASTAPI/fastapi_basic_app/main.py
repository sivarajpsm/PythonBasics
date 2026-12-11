"""
Week 1 - Day 4 - Assignment 1: Basic FastAPI Application

Run:
    uvicorn main:app --reload

Browser:
    http://127.0.0.1:8000/
    http://127.0.0.1:8000/greet/Sivaraj
    http://127.0.0.1:8000/docs
"""

# STEP 1 - Import the FastAPI framework
from fastapi import FastAPI


# STEP 2 - Create the application instance
app = FastAPI(
    title="Day 4 - Basic FastAPI App",
    description="A beginner-friendly API built with FastAPI.",
    version="1.0.0",
)


# STEP 3 - Define the root GET endpoint
@app.get("/")
def home():
    """Return a welcome message as JSON."""
    return {
        "message": "Hello, FastAPI",
        "application": "Week 1 - Day 4 Basic FastAPI App",
    }


# STEP 4 - Define a GET endpoint with a path parameter
@app.get("/greet/{name}")
def greet_user(name: str):
    """Return a greeting containing the name supplied in the URL."""
    clean_name = name.strip()

    return {
        "message": f"Hello, {clean_name}!",
        "name": clean_name,
    }


# STEP 5 - Add a small health-check endpoint
@app.get("/health")
def health_check():
    """Indicate that the API is responding."""
    return {"status": "healthy"}
