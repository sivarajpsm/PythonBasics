# Student Grade Management System
### Full-stack Python application: Streamlit + FastAPI + SQLite

A portfolio-oriented project combining a Streamlit frontend, FastAPI REST backend, and SQLite persistence. It demonstrates frontend/backend separation, CRUD operations, API validation, layered business logic, database access, and automated tests.

## 1. Features

- Add, view, search, edit, and delete students.
- Calculate grades using the Day 2 assignment scale.
- Display student count, average, highest, and lowest marks.
- Persist records in SQLite across browser refreshes and application restarts.
- Validate names and marks on the backend.
- Interactive API documentation through Swagger UI.
- Automated tests for grade boundaries and request validation.

## 2. Technology stack

| Technology | Responsibility |
|---|---|
| Python 3.11+ | Programming language |
| Streamlit | Frontend / user interface |
| FastAPI | Backend REST API |
| Pydantic | Request validation and schemas |
| SQLAlchemy | Object-relational mapping (ORM) |
| SQLite | Persistent relational database |
| Requests | Frontend-to-backend HTTP communication |
| Pandas | Tabular data display |
| Pytest | Automated tests |
| Uvicorn | ASGI server for FastAPI |

## 3. Architecture

```mermaid
flowchart TB
  U[User / Browser] <--> UI[Streamlit Frontend]
  UI <-->|HTTP JSON| API[FastAPI Application]
  API --> R[API Routers]
  R --> P[Pydantic Schemas]
  R --> S[Service Layer]
  S --> ORM[SQLAlchemy Data Access]
  ORM <--> DB[(SQLite Database)]
```

### Add-student request flow

1. User enters a name and mark in Streamlit.
2. Streamlit sends `POST /api/students` with JSON.
3. FastAPI validates the request using Pydantic.
4. The service layer applies business rules and calculates the grade.
5. SQLAlchemy saves the student in SQLite.
6. FastAPI returns the created record.
7. Streamlit displays the result.

**Design rule:** Streamlit owns presentation. FastAPI owns validation, business rules, and data access. The frontend never queries SQLite directly.

## 4. Folder structure

```text
student-grade-management/
├── backend/
│   └── app/
│       ├── main.py
│       ├── database.py
│       ├── models.py
│       ├── schemas.py
│       ├── routers/
│       │   ├── students.py
│       │   └── statistics.py
│       └── services/
│           ├── grade_service.py
│           └── student_service.py
├── frontend/
│   └── streamlit_app.py
├── tests/
│   ├── test_grade_service.py
│   └── test_schemas.py
├── requirements.txt
└── README.md
```

| File | Responsibility |
|---|---|
| `main.py` | Creates FastAPI app and registers routers |
| `database.py` | Configures engine, session factory, and DB dependency |
| `models.py` | Defines SQLAlchemy Student entity |
| `schemas.py` | Defines Pydantic request models |
| `routers/students.py` | Student CRUD HTTP endpoints |
| `routers/statistics.py` | Class statistics endpoint |
| `services/grade_service.py` | Mark validation and grade calculation |
| `services/student_service.py` | Student use cases and persistence |
| `streamlit_app.py` | UI and HTTP calls to backend |

## 5. Business rules

### Name validation
- Cannot be empty.
- Maximum 30 characters.
- Only letters and spaces are accepted.
- Leading/trailing whitespace is removed.
- Name is title-cased.
- Duplicate names are allowed; student ID uniquely identifies a record.

### Mark validation
Marks must be in the inclusive range 0–100. Validation is enforced by the backend, even if the frontend also constrains the input widget.

### Grade scale

| Mark | Grade |
|---|---|
| 90–100 | A |
| 80–89 | B |
| 70–79 | C |
| 60–69 | D |
| 0–59 | E |

The grade is calculated by the backend and is never accepted as user input.

### Statistics
The backend calculates student count, average, highest, and lowest marks. With no students, count and average are zero and highest/lowest are null.

## 6. REST API reference

Base URL: `http://127.0.0.1:8000`

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API welcome |
| GET | `/health` | Health check |
| GET | `/api/students` | List students |
| GET | `/api/students?search=arun` | Search by name |
| GET | `/api/students/{id}` | Get one student |
| POST | `/api/students` | Create student |
| PUT | `/api/students/{id}` | Replace name and mark |
| PATCH | `/api/students/{id}` | Update selected fields |
| DELETE | `/api/students/{id}` | Delete student |
| GET | `/api/statistics` | Class statistics |

### Example request

`POST /api/students`

```json
{
  "name": "Arun",
  "mark": 85
}
```

Example response:

```json
{
  "id": 1,
  "name": "Arun",
  "mark": 85,
  "grade": "B"
}
```

### HTTP status codes

| Code | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Resource created |
| 404 | Student ID not found |
| 422 | Request validation failed |
| 500 | Unexpected server error |

Interactive API documentation: `http://127.0.0.1:8000/docs`.

## 7. Important concepts explained

### Streamlit `st.session_state`
Streamlit reruns its script when users interact with widgets. Session state preserves UI-related values across reruns within the active session. This project uses it for the API URL and transient UI state. Student records are stored persistently in SQLite through FastAPI.

### FastAPI dependency injection
`Depends(get_db)` provides a database session to an endpoint. The dependency closes the session after the request. This is conceptually similar to dependency injection in ASP.NET Core.

### Pydantic
Pydantic validates incoming request data before business logic runs. Invalid marks or names produce a validation response.

### SQLAlchemy ORM
Object-relational mapping (ORM) maps Python classes to relational database tables. The `Student` model represents the `students` table.

### Service layer
Routes handle HTTP concerns; services handle application use cases. This separation improves maintainability and testability.

## 8. Setup and execution

Prerequisites: Python 3.11+, terminal, and an IDE such as Visual Studio Code.

### Clone

```bash
git clone <your-repository-url>
cd student-grade-management
```

### Virtual environment — Windows PowerShell

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### Virtual environment — macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Start the FastAPI backend

Run from the repository root:

```bash
uvicorn backend.app.main:app --reload
```

- API: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`
- Health: `http://127.0.0.1:8000/health`

Keep this terminal running.

### Start the Streamlit frontend

Open a second terminal, activate the same virtual environment, then run:

```bash
streamlit run frontend/streamlit_app.py
```

The browser normally opens at `http://localhost:8501`.

**Start FastAPI before Streamlit.** The frontend communicates with the backend over HTTP.

Stop each application with `Ctrl+C` in its terminal.

The SQLite file `student_grades.db` is created in the backend process working directory. It is excluded from Git.

## 9. Run tests

From the repository root:

```bash
pytest -v
```

The included unit tests cover grade boundaries, invalid marks, name normalization, and invalid names. They do not yet constitute full API integration or browser end-to-end coverage.

## 10. .NET concept mapping

For developers familiar with C# and ASP.NET Core:

| This project | Conceptual .NET equivalent |
|---|---|
| Uvicorn | Kestrel |
| FastAPI route | ASP.NET Core endpoint / controller action |
| Pydantic schema | Request/response DTO with validation |
| `Depends()` | Dependency injection |
| SQLAlchemy model | Entity Framework entity |
| SQLAlchemy session | Entity Framework `DbContext` |
| Service layer | Application/business service |
| Requests | `HttpClient` |
| Streamlit | Separate client application |

These are conceptual mappings, not exact implementation equivalents. Streamlit and ASP.NET Core have different execution lifecycles.

## 11. Development roadmap

| Phase | Enhancement |
|---|---|
| 1 | Current foundation: CRUD, API validation, SQLite, UI |
| 2 | API integration tests and error handling |
| 3 | Pagination, sorting, and richer search |
| 4 | Structured logging and centralized exception handling |
| 5 | Environment-based configuration |
| 6 | Authentication and role-based authorization |
| 7 | Docker and Docker Compose |
| 8 | Continuous integration and deployment |

## 12. Current limitations

This is a learning and portfolio foundation, not a production-hardened system.

- Authentication and authorization are not implemented.
- SQLite is intended for local learning and modest workloads.
- Database schema migrations are not configured.
- API integration and browser end-to-end tests are future work.
- CORS is configured for local development origins.
- The frontend uses synchronous HTTP requests with a timeout.

## 13. Portfolio description

**Student Grade Management System — Full Stack Python**

Designed and developed a full-stack student management application using Streamlit, FastAPI, and SQLite. Implemented RESTful CRUD APIs, Pydantic request validation, layered business logic, database persistence using SQLAlchemy, grade calculation, student search, and class performance statistics. Integrated the Streamlit frontend with the FastAPI backend over HTTP and added automated unit tests.

### Skills demonstrated
Frontend/backend separation · REST API design · Python architecture · Data validation · SQL database persistence · CRUD · Automated testing · Technical documentation

## Learning references

- [Streamlit](https://docs.streamlit.io/)
- [FastAPI](https://fastapi.tiangolo.com/)
- [Pydantic](https://docs.pydantic.dev/)
- [SQLAlchemy](https://docs.sqlalchemy.org/)
- [Python](https://docs.python.org/3/)
