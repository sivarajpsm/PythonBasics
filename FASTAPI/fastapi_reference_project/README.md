# FastAPI Reference API — Learning Repository

A structured, hands-on reference project for learning FastAPI by building a small Task Management REST API. The goal is not only to make endpoints work, but to understand **how an HTTP request travels through the application**, why the project is split into layers, and how the concepts compare with ASP.NET Core.

**Stack:** Python 3.10+, FastAPI, Pydantic v2, Uvicorn, SQLAlchemy 2.x, SQLite, pytest.

> Learning note: This is an educational reference application. It is not a production-ready template. Before production use, add authentication and authorization, database migrations, configuration/secrets management, structured observability, deployment hardening, and operational safeguards.

## 1. What you will learn

| Area | Concepts demonstrated |
|---|---|
| API fundamentals | REST resources, HTTP methods, status codes |
| Routing | `@app.get`, `@router.post`, `APIRouter`, route prefixes and tags |
| Inputs | Path parameters, query parameters, JSON request bodies |
| Validation | Pydantic models, types, `Field`, validation errors |
| Outputs | `response_model`, ORM-to-schema conversion |
| Errors | `HTTPException`, 404, automatic 422 validation response |
| Composition | Routers, modules, service layer |
| Dependency injection | `Depends`, per-request database session |
| Persistence | SQLAlchemy ORM, SQLite, `Session`, CRUD |
| Cross-cutting concerns | Middleware, request ID, logging |
| Application lifecycle | Lifespan startup and shutdown |
| Quality | pytest, FastAPI `TestClient`, dependency overrides |
| API documentation | OpenAPI JSON, Swagger UI, ReDoc |

## 2. Architecture at a glance

### 2.1 Request and response flow

```mermaid
flowchart TD
    A[Client: Swagger / Postman / Browser] -->|HTTP request| B[Uvicorn ASGI server]
    B --> C[FastAPI application]
    C --> D[Middleware: request ID and timing]
    D --> E[APIRouter: match method and path]
    E --> F[FastAPI dependency resolution]
    F --> G[Pydantic request validation]
    G --> H[Route handler]
    H --> I[TaskService: business operation]
    I --> J[SQLAlchemy Session]
    J --> K[(SQLite database)]
    K --> J
    J --> I
    I --> H
    H --> L[Pydantic response model]
    L --> M[JSON HTTP response]
    M --> D
    D --> B
    B --> A
```

**How to read this:** Uvicorn receives the network request and serves the ASGI application. FastAPI matches the route, resolves dependencies, validates request data, and invokes the endpoint. The endpoint delegates task operations to the service. The service uses a SQLAlchemy session to read or write SQLite. FastAPI validates/serializes the returned object using the response model and sends JSON to the client.

### 2.2 Layer responsibilities

```mermaid
flowchart TB
    Client[HTTP Client]
    subgraph API[Presentation / API layer]
      Main[main.py]
      Router[api/routes/tasks.py]
    end
    subgraph Application[Application layer]
      Schema[schemas/task.py]
      Service[services/task_service.py]
      DI[db/session.py and dependencies.py]
    end
    subgraph Persistence[Persistence layer]
      ORM[models/task.py]
      DB[(SQLite)]
    end
    Client --> Main --> Router
    Router --> Schema
    Router --> Service
    Router --> DI
    Service --> ORM
    DI --> DB
    ORM --> DB
```

| Layer | Project location | Responsibility | .NET analogy |
|---|---|---|---|
| Application bootstrap | `app/main.py` | Creates and configures the FastAPI app | `Program.cs` |
| HTTP endpoints | `app/api/routes/` | Maps HTTP methods and URLs to Python functions | Controllers / Minimal API route handlers |
| API contracts | `app/schemas/` | Validates request data and shapes responses | Request/response DTOs; commonly Data Annotations plus JSON contracts |
| Business operations | `app/services/` | Implements task use cases | Application services |
| ORM entities | `app/models/` | Maps Python classes to database tables | EF Core entity classes |
| Database setup | `app/db/` | Engine, session factory, session dependency | `DbContext` registration and scoped context lifecycle |
| Cross-cutting | middleware / exceptions | Request logging, IDs, error responses | ASP.NET Core middleware and exception handling |

The analogies are conceptual, not exact equivalences. FastAPI and ASP.NET Core have different runtime and framework internals.

## 3. Project structure

```text
fastapi-reference-project/
├── app/
│   ├── api/
│   │   └── routes/
│   │       └── tasks.py          # HTTP endpoints for task resources
│   ├── core/
│   │   └── config.py             # Application and database settings
│   ├── db/
│   │   ├── base.py               # Imports ORM models for metadata registration
│   │   └── session.py            # SQLAlchemy engine, session factory, Depends
│   ├── models/
│   │   └── task.py               # SQLAlchemy table mapping
│   ├── schemas/
│   │   └── task.py               # Pydantic input/output models
│   ├── services/
│   │   └── task_service.py       # CRUD and query logic
│   ├── dependencies.py           # Reusable dependency type alias example
│   ├── exceptions.py             # Generic unexpected-error response handler
│   ├── middleware.py             # Request ID and timing middleware
│   └── main.py                   # FastAPI application composition
├── docs/
│   └── CODE_WALKTHROUGH.md       # Detailed, file-by-file learning guide
├── tests/
│   ├── conftest.py               # Isolated test DB and dependency override
│   └── test_tasks.py             # API behavior tests
├── .gitignore
├── README.md
└── requirements.txt
```

## 4. Prerequisites

Install:

1. Python 3.10 or later.
2. Visual Studio Code or another Python IDE.
3. Git.
4. A terminal (PowerShell on Windows, Bash/Zsh on macOS/Linux).

Verify Python and Git:

```powershell
py --version
git --version
```

On macOS/Linux, use `python3 --version`.

## 5. Create the project environment

### Option A — Use this repository

Extract or clone the repository, then open a terminal at the folder containing `requirements.txt`.

### Option B — Create the folder yourself

```powershell
mkdir fastapi-reference-project
cd fastapi-reference-project
```

Create and activate a virtual environment:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, either use a permitted execution policy for your environment or activate from Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Upgrade pip and install packages:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Confirm installation:

```bash
python -m pip show fastapi uvicorn sqlalchemy pydantic pytest httpx
```

### Why use a virtual environment?

A virtual environment isolates this project's Python packages from other projects and the system Python installation.

**.NET comparison:** It is not a direct equivalent of a .NET project or NuGet package cache. Think of it as a project-specific Python interpreter environment with its own installed packages. `requirements.txt` is the package list used to reproduce the environment; it is broadly comparable in purpose to declaring NuGet dependencies, although the mechanisms differ.

## 6. Run the application

From the project root:

```bash
uvicorn app.main:app --reload
```

Breakdown of the command:

- `uvicorn`: starts the ASGI web server.
- `app.main`: imports the Python module `app/main.py`.
- `:app`: selects the FastAPI object named `app` inside that module.
- `--reload`: watches source files and restarts the development server after code changes. Do not use reload mode as a production process manager.

**.NET comparison:** Uvicorn is conceptually similar to the web server role played by Kestrel. FastAPI is the web framework/application layer; Uvicorn is the ASGI server that hosts it.

Open these URLs:

| URL | What to expect |
|---|---|
| http://127.0.0.1:8000/ | Welcome JSON |
| http://127.0.0.1:8000/health | Health response |
| http://127.0.0.1:8000/docs | Interactive Swagger UI |
| http://127.0.0.1:8000/redoc | ReDoc API reference |
| http://127.0.0.1:8000/openapi.json | OpenAPI document |

Stop the server with `Ctrl+C`.

## 7. Exercise every REST method

Use Swagger UI at `/docs`. Expand an endpoint, select **Try it out**, provide inputs, and select **Execute**.

| Method | URL | Example purpose | Expected success status |
|---|---|---|---|
| GET | `/` | Welcome | 200 |
| GET | `/health` | Health check | 200 |
| POST | `/api/v1/tasks` | Create task | 201 |
| GET | `/api/v1/tasks` | List tasks | 200 |
| GET | `/api/v1/tasks/{task_id}` | Read one | 200 |
| PUT | `/api/v1/tasks/{task_id}` | Replace editable fields | 200 |
| PATCH | `/api/v1/tasks/{task_id}` | Change supplied fields | 200 |
| DELETE | `/api/v1/tasks/{task_id}` | Delete task | 204 |

Example POST JSON:

```json
{
  "title": "Learn FastAPI",
  "description": "Understand REST endpoints and dependencies",
  "priority": 2,
  "completed": false
}
```

Example list query:

```text
/api/v1/tasks?skip=0&limit=10&completed=false&search=FastAPI
```

### PUT versus PATCH

- **PUT:** send the complete editable representation. In this project, `TaskCreate` is reused as the complete editable payload for replacement.
- **PATCH:** send only the fields you want to change. `TaskUpdate` makes fields optional and the service uses `model_dump(exclude_unset=True)` so omitted fields are not overwritten.

Try invalid data, such as a blank title or priority `99`. FastAPI/Pydantic should return a validation response with status `422`. Try an unknown task ID to observe `404`.

## 8. Understand the database

The app uses SQLite. On startup, the lifespan function calls `create_db_tables()`. The database file `fastapi_reference.db` is created in the project root when the application runs.

The `Task` ORM model maps to the `tasks` table. SQLAlchemy's `Engine` manages database connectivity; `SessionLocal` creates sessions; `get_db()` yields one session to a request and closes it in `finally`.

**.NET comparison:**

| Python / SQLAlchemy | Conceptual .NET / EF Core comparison |
|---|---|
| ORM model class | EF Core entity |
| `mapped_column()` | Entity property / EF column mapping |
| `create_engine()` | Database provider/connection infrastructure |
| `sessionmaker()` | Factory for unit-of-work sessions; not identical to `DbContextOptions` |
| `Session` | Similar unit-of-work role to `DbContext` |
| `db.add()` | `DbSet.Add()` |
| `db.get()` | `Find()` / key lookup |
| `db.commit()` | `SaveChanges()` plus transaction commit semantics |
| `select(Task)` | LINQ query over a `DbSet` |
| `db.scalars(stmt).all()` | Materializing query results, e.g. `ToList()` |

These are conceptual mappings. SQLAlchemy's `Session` and EF Core's `DbContext` have similarities, but their exact lifecycles and APIs differ.

## 9. Run automated tests

With the virtual environment active:

```bash
pytest -v
```

The test fixture creates an in-memory SQLite database and overrides the application's `get_db` dependency. This keeps tests isolated from the local development database.

The tests cover:
- Root and health endpoints.
- Create, read, replace, partial update, and delete.
- Validation failure and missing resources.
- Filtering and text search.

## 10. Troubleshooting

| Symptom | Check |
|---|---|
| `uvicorn` is not recognized | Activate `.venv`; run `python -m uvicorn app.main:app --reload` |
| `ModuleNotFoundError: app` | Run the command from the repository root, not inside `app/` |
| `No module named fastapi` | Activate the intended venv and install `requirements.txt` |
| PowerShell activation blocked | Use Command Prompt activation or your organization's approved PowerShell policy |
| Port 8000 already in use | Run `uvicorn app.main:app --reload --port 8001` |
| Table not found | Check startup logs and ensure the app lifespan ran |
| Old records appear | The SQLite file persists between runs; delete `fastapi_reference.db` only if you intentionally want to reset local learning data |
| Test import error | Run `pytest` from the repository root with dependencies installed |

## 11. Learning sequence

1. Read `app/main.py` and understand application creation.
2. Read `app/api/routes/tasks.py` and identify the HTTP method, URL, input, and output for each endpoint.
3. Read `app/schemas/task.py` and experiment with validation constraints.
4. Read `app/services/task_service.py` and follow create/read/update/delete operations.
5. Read `app/models/task.py` and `app/db/session.py` to understand persistence.
6. Read `app/middleware.py` and `app/exceptions.py`.
7. Run the API and inspect the generated `/docs`.
8. Run `pytest -v` and read `tests/`.

For the detailed explanation of each file and code block, continue to [`docs/CODE_WALKTHROUGH.md`](docs/CODE_WALKTHROUGH.md).

## 12. Scope and next improvements

This repository intentionally starts with synchronous SQLAlchemy and a local SQLite database to keep the request lifecycle visible. It does not yet implement authentication, authorization, database migrations, rate limiting, or production deployment configuration.

Suggested follow-on modules:

- OAuth2/JWT authentication and role-based authorization.
- Alembic migrations instead of relying on `create_all()` for schema evolution.
- Async endpoints and SQLAlchemy `AsyncSession`.
- CORS configuration and security headers.
- File upload/download and background tasks.
- Structured logging, metrics, tracing, and health/readiness checks.
- Docker image and deployment.

## 13. Official references

- [FastAPI documentation](https://fastapi.tiangolo.com/)
- [FastAPI bigger applications](https://fastapi.tiangolo.com/tutorial/bigger-applications/)
- [FastAPI dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/)
- [FastAPI middleware](https://fastapi.tiangolo.com/tutorial/middleware/)
- [FastAPI testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [Pydantic documentation](https://docs.pydantic.dev/)
- [SQLAlchemy ORM Quick Start](https://docs.sqlalchemy.org/en/20/orm/quickstart.html)
- [SQLAlchemy Session Basics](https://docs.sqlalchemy.org/en/20/orm/session_basics.html)


## 14. Reading the inline code documentation

The Python source files include:
- A module docstring at the top of each module explaining its responsibility.
- A class docstring describing the class purpose.
- A method/function docstring describing behavior, inputs, outputs, and relevant errors.
- Inline comments only where the implementation decision may not be obvious.

In Python, these triple-quoted descriptions are called **docstrings**. They can be inspected at runtime with `help(TaskService.create)` or `TaskService.create.__doc__`. They also appear in many IDE tooltips. This is the Python documentation convention; it is not the same syntax as C# XML documentation comments such as `/// <summary>`.
