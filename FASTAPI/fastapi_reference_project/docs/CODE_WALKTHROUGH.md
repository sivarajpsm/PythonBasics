# Code Walkthrough — FastAPI Reference API

This guide explains the implementation in execution order. Read it alongside the source files. It is written for someone who understands C# and ASP.NET Core and is learning Python/FastAPI.

## 1. Start with the entry point: `app/main.py`

The application entry point creates the FastAPI instance, registers middleware, exception handling, routers, and the application lifespan.

### 1.1 Imports

```python
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
```

- `logging` is Python's standard logging library.
- `asynccontextmanager` turns an asynchronous generator into an asynchronous context manager.
- `FastAPI` is the framework class used to create the API application.

**.NET comparison:** This file has a role similar to `Program.cs`, where an ASP.NET Core application is built and middleware/routes/services are registered.

### 1.2 Lifespan

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_tables()
    yield
```

The code before `yield` runs during application startup. The code after `yield` runs during shutdown. Here, startup ensures the SQLite tables exist.

- `async def` declares an asynchronous function.
- `yield` marks the point between startup and shutdown phases in this lifespan context manager.
- The `app` argument is the application instance supplied by FastAPI.

**.NET comparison:** Think of startup/shutdown lifecycle hooks and hosted-service initialization/cleanup. It is not a direct one-to-one replacement for `IHostedService`.

### 1.3 Create and configure the app

```python
app = FastAPI(
    title=APP_TITLE,
    version=APP_VERSION,
    description="A learning reference demonstrating common FastAPI REST API patterns.",
    lifespan=lifespan,
)
```

This creates the ASGI application object. Metadata appears in the generated OpenAPI document and Swagger UI. The lifespan handler is attached to the app.

### 1.4 Register cross-cutting behavior and routes

```python
app.middleware("http")(request_context_middleware)
app.add_exception_handler(Exception, unexpected_error_handler)
app.include_router(tasks_router)
```

- Middleware wraps request/response processing.
- The exception handler provides a generic JSON response for otherwise unhandled exceptions.
- `include_router` adds all task endpoints defined in the router module.

**.NET comparison:** Middleware registration and endpoint mapping in the ASP.NET Core request pipeline.

### 1.5 Root and health endpoints

```python
@app.get("/")
def root():
    return {"message": "Welcome", "docs": "/docs"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
```

`@app.get` is a decorator that registers a Python function as an HTTP GET endpoint. Returning a Python dictionary is automatically serialized as JSON by FastAPI.

The health endpoint here is intentionally simple: it reports that the process can answer requests. It does not perform a database connectivity check.

**.NET comparison:** Similar in purpose to `app.MapGet("/", () => Results.Ok(...))` in Minimal APIs.

## 2. Route layer: `app/api/routes/tasks.py`

The route layer translates HTTP into application operations. It should not contain complicated database logic.

### 2.1 Router

```python
router = APIRouter(prefix="/api/v1/tasks", tags=["Tasks"])
```

`APIRouter` groups related endpoints. The prefix is prepended to every route in this module. Tags group the operations in Swagger UI.

For example, `@router.get("/{task_id}")` becomes `/api/v1/tasks/{task_id}`.

**.NET comparison:** Similar organizational intent to an `[ApiController]` controller with a route prefix, although `APIRouter` is a router object rather than a controller class.

### 2.2 POST — create a resource

```python
@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate, db: Session = Depends(get_db)):
    return TaskService.create(db, payload)
```

Read the function signature:

- `payload: TaskCreate` tells FastAPI to parse the JSON request body and validate it against the Pydantic schema.
- `db: Session = Depends(get_db)` tells FastAPI to call `get_db` and inject the yielded SQLAlchemy session.
- `response_model=TaskRead` defines the response contract.
- `201 Created` is the HTTP status for successful resource creation.

The route delegates the operation to `TaskService`.

**.NET comparison:** A controller action accepting a request DTO, receiving a service through dependency injection, and returning `CreatedAt...` or another typed result.

### 2.3 GET — list resources with query parameters

```python
def list_tasks(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    completed: bool | None = Query(None),
    search: str | None = Query(None, min_length=1, max_length=100),
    db: Session = Depends(get_db),
):
```

FastAPI treats these scalar parameters as query parameters because they are not path parameters or body models.

- `skip`: how many records to skip.
- `limit`: maximum number of records to return.
- `completed`: optional Boolean filter.
- `search`: optional title search.
- `Query(...)`: adds defaults and validation constraints.

`bool | None` is Python's union type notation: the value may be a Boolean or `None`. `None` means the caller did not supply the filter.

**.NET comparison:** Similar to action parameters bound from query string, e.g. `[FromQuery] int skip = 0`.

### 2.4 GET — retrieve one resource

```python
@router.get("/{task_id}", response_model=TaskRead)
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = TaskService.get(db, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task was not found")
    return task
```

`{task_id}` is a path parameter. The `int` annotation tells FastAPI to parse it as an integer and validate it. If the task does not exist, `HTTPException` ends request processing with a 404 response.

**.NET comparison:** Route parameter binding such as `GET /tasks/{id:int}` and returning `NotFound()`.

### 2.5 PUT — replace editable fields

PUT accepts `TaskCreate`, which requires the full editable payload (with defaults where defined). The service assigns every field from that payload to the existing object.

The endpoint returns 404 if the requested resource does not exist.

**Important:** PUT and PATCH have different contracts in this project. PUT is the complete replacement operation; PATCH is partial.

### 2.6 PATCH — update only supplied fields

PATCH accepts `TaskUpdate`, whose fields are optional.

The service calls:

```python
payload.model_dump(exclude_unset=True)
```

`model_dump()` converts the Pydantic model to a Python dictionary. `exclude_unset=True` excludes fields the client did not send. This is what prevents an omitted field from being reset to its default.

For example, a request body of `{"completed": true}` changes only `completed`.

### 2.7 DELETE — remove a resource

The endpoint asks the service to delete the row. If no row exists, it returns 404. Otherwise it returns `204 No Content`.

A 204 response deliberately has no response body.

## 3. API contracts: `app/schemas/task.py`

Pydantic models define the data accepted from and returned to clients. They are not the database tables.

### 3.1 Create schema

```python
class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1000)
    priority: int = Field(default=3, ge=1, le=5)
    completed: bool = False
```

- `BaseModel` enables Pydantic parsing and validation.
- `Field` adds constraints and metadata.
- `ge` means greater than or equal to.
- `le` means less than or equal to.
- Defaults apply when optional input is omitted.

If `title` is empty or `priority` is outside the permitted range, FastAPI returns a validation response (normally HTTP 422).

### 3.2 Update schema

Every field is optional because PATCH may send any subset of fields. `exclude_unset=True` distinguishes omitted fields from fields explicitly sent by the client.

### 3.3 Read schema

```python
class TaskRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    ...
```

`from_attributes=True` allows Pydantic to read values from object attributes, including a SQLAlchemy ORM object. This lets the API return a stable response schema without manually constructing a dictionary.

**.NET comparison:** Request and response DTOs, often validated with Data Annotations or a validation library. Pydantic models combine parsing, validation, type information, and schema generation.

## 4. Database configuration: `app/db/session.py`

### 4.1 Declarative base

```python
class Base(DeclarativeBase):
    pass
```

All SQLAlchemy mapped classes inherit from `Base`. SQLAlchemy collects their table metadata through this base.

### 4.2 Engine and session factory

```python
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
```

- `create_engine` configures database connectivity.
- SQLite's `check_same_thread=False` is used for this FastAPI/SQLite example because request handling may involve different threads.
- `sessionmaker` is a factory that creates SQLAlchemy `Session` objects.
- The factory is configured once; individual sessions are created per request.

### 4.3 Yield dependency and cleanup

```python
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

FastAPI calls this dependency when resolving `Depends(get_db)`. The yielded session is made available to the endpoint. The `finally` block closes it after request processing, including when an error occurs.

**.NET comparison:** A scoped `DbContext` resolved for a request and disposed at the end of the scope. SQLAlchemy `Session` is similar in unit-of-work role, but it is not literally an EF Core `DbContext`.

### 4.4 Create tables

`create_db_tables()` imports the mapped model module so its table is registered in `Base.metadata`, then calls `Base.metadata.create_all(bind=engine)`.

This is convenient for a small learning app. For evolving production schemas, use a migration tool such as Alembic rather than relying on `create_all()`.

## 5. ORM entity: `app/models/task.py`

```python
class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
```

- `Task` is a Python class mapped to a relational table.
- `__tablename__` sets the database table name.
- `Mapped[int]` and `Mapped[str]` declare mapped attribute types.
- `mapped_column` configures the database column.
- `primary_key=True` identifies the primary key.
- `nullable=False` makes the column required in the database.
- `index=True` asks the database to maintain an index for lookup performance.

**.NET comparison:** An EF Core entity class and its property configuration. SQLAlchemy 2.x's typed declarative mapping uses `Mapped` and `mapped_column`.

## 6. Service layer: `app/services/task_service.py`

The service owns task operations and SQLAlchemy queries. It is called by the route layer.

### Create

```python
task = Task(**payload.model_dump())
db.add(task)
db.commit()
db.refresh(task)
return task
```

1. `model_dump()` converts the validated request model to a dictionary.
2. `Task(**...)` creates an ORM object using dictionary keyword arguments.
3. `db.add()` stages the new object in the session.
4. `db.commit()` commits the transaction.
5. `db.refresh()` reloads database-generated values, such as the primary key.
6. Return the ORM object; the response model serializes it.

### Read

```python
return db.get(Task, task_id)
```

`Session.get` retrieves an entity by its primary key, returning `None` if it is absent.

### List, filter, and search

```python
stmt = select(Task).order_by(Task.id).offset(skip).limit(limit)
```

This constructs a SQL query. Optional `.where(...)` clauses add filters. `db.scalars(stmt).all()` executes it and returns ORM entities.

**.NET comparison:** Conceptually similar to building an `IQueryable<Task>` with `Where`, `OrderBy`, `Skip`, and `Take`, then materializing it with `ToList()`.

### Update

The service loads the existing row, assigns the new values, commits, refreshes, and returns it.

### Delete

The service loads the row, calls `db.delete(task)`, commits, and returns `True`. If the row does not exist, it returns `False`.

## 7. Dependency alias: `app/dependencies.py`

`DbSession` is an example of a reusable `Annotated` type alias combining the SQLAlchemy `Session` type with FastAPI's `Depends(get_db)` declaration.

It is included as a learning reference. The current task endpoints use the more explicit `db: Session = Depends(get_db)` syntax so the dependency is easy to recognize when first learning FastAPI.

## 8. Middleware: `app/middleware.py`

Middleware executes around the request/response cycle.

This middleware:
1. Reads an incoming `X-Request-ID` header or generates a UUID.
2. Stores the ID on `request.state`.
3. Records the start time.
4. Calls `call_next(request)` to continue through the application.
5. Calculates elapsed time.
6. Adds `X-Request-ID` to the response.
7. Logs method, path, status, duration, and request ID.

**.NET comparison:** Similar to ASP.NET Core middleware that receives `HttpContext`, calls the next delegate, and inspects or modifies the response.

## 9. Exception handler: `app/exceptions.py`

The generic handler returns a controlled HTTP 500 JSON response and includes the request ID when available. It deliberately does not expose raw exception details to clients.

Expected client errors, such as a missing task, are raised explicitly as `HTTPException(404, ...)` in the route. Request validation errors are handled by FastAPI's built-in validation handling.

For a production system, configure detailed server-side exception logging and consider dedicated handlers for domain exceptions. Avoid returning internal stack traces or secrets to clients.

## 10. Configuration: `app/core/config.py`

This module centralizes the application title, version, and SQLite connection URL. The database path is derived from the project location so the app does not depend on the terminal's current working directory for the database filename.

A production app should load environment-specific settings and secrets from environment variables or a secrets manager rather than hardcoding credentials.

## 11. Tests: `tests/conftest.py` and `tests/test_tasks.py`

### Test fixture

The fixture creates a temporary in-memory SQLite engine, creates tables, and overrides `get_db` so API requests use the test database.

```python
app.dependency_overrides[get_db] = override_get_db
```

FastAPI's dependency override feature is useful for substituting a test database, mock service, or test identity.

The fixture clears the override and disposes of the test engine after the test.

### Test client

`TestClient` sends requests to the ASGI app without starting a separate Uvicorn process. The tests assert status codes and response data for the API's expected behavior.

Run:

```bash
pytest -v
```

## 12. Follow one request from beginning to end

Example: `POST /api/v1/tasks`

1. A client sends JSON to Uvicorn.
2. Uvicorn forwards the ASGI request to FastAPI.
3. Middleware assigns a request ID and starts timing.
4. FastAPI matches the POST route in `tasks.py`.
5. FastAPI resolves `Depends(get_db)` and obtains a SQLAlchemy session.
6. FastAPI parses and validates JSON against `TaskCreate`.
7. The route calls `TaskService.create(db, payload)`.
8. The service creates a `Task` ORM object.
9. SQLAlchemy adds and commits the object to SQLite.
10. SQLAlchemy refreshes the object to obtain generated values such as `id`.
11. The route returns the object.
12. FastAPI validates/serializes it with `TaskRead`.
13. Middleware adds the request ID response header and logs elapsed time.
14. FastAPI/Uvicorn sends the HTTP response to the client.
15. The dependency cleanup closes the database session.

## 13. Concept map: FastAPI and ASP.NET Core

| FastAPI / Python | ASP.NET Core / C# concept | Notes |
|---|---|---|
| `FastAPI()` | `WebApplication` / host setup | Creates the API application |
| Uvicorn | Kestrel | ASGI server vs ASP.NET Core web server |
| `@app.get`, `@router.post` | `MapGet`, `MapPost`, controller action attributes | Route registration |
| `APIRouter` | Controller/route grouping | Groups related endpoints |
| Pydantic `BaseModel` | DTO + validation attributes | Parses and validates data |
| Type hints | C# type declarations | Used by FastAPI/Pydantic for validation/schema generation |
| `Depends` | Built-in dependency injection | Resolves per-request dependencies |
| `HTTPException` | `NotFound()`, `BadRequest()`, exception middleware | Produces HTTP error responses |
| Middleware | ASP.NET Core middleware | Wraps request processing |
| SQLAlchemy ORM model | EF Core entity | Maps class to table |
| SQLAlchemy `Session` | EF Core `DbContext` (conceptual) | Unit-of-work and database interaction |
| `pytest` | xUnit/NUnit | Test framework |
| `TestClient` | `WebApplicationFactory` / in-memory test host (conceptual) | Sends test requests into the app |
| `/docs` OpenAPI UI | Swagger UI / Swashbuckle | Interactive API documentation |

## 14. Important learning cautions

- FastAPI can run synchronous `def` endpoints and asynchronous `async def` endpoints. This sample uses synchronous SQLAlchemy calls and synchronous route handlers.
- Do not add `async` just because the framework supports it. Async code should use compatible non-blocking libraries; calling blocking database operations directly from an async endpoint can block the event loop.
- `create_all()` creates missing tables; it does not replace a database migration strategy.
- SQLite is appropriate for a small local learning app. Production database selection depends on deployment and workload requirements.
- The sample does not implement authentication or authorization. Do not expose it as a public production API without adding those controls.
- The generic exception handler is a learning example. Add proper server-side logging and domain-specific error handling before production.


## 15. How to read the source comments and method summaries

Each source module begins with a module docstring explaining the file's responsibility. Classes and public functions/methods have docstrings explaining their purpose. Where useful, a docstring also explains parameters, return values, error behavior, or the distinction between similar operations.

Inline comments are deliberately reserved for non-obvious decisions, such as:
- Why a request-scoped SQLAlchemy session is closed in a `finally` block.
- Why PATCH uses `exclude_unset=True`.
- Why a 204 response has no body.
- Why a test overrides the production database dependency.

This follows normal Python documentation practice. In C#, the closest familiar convention is XML documentation (`/// <summary>...</summary>`), while Python uses triple-quoted docstrings. Comments should explain **why** a decision exists, not simply repeat what the next line already says.
