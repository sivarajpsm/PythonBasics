# PythonBasics

A hands-on Python learning repo. Each folder is a small, self-contained project that introduces a new concept. They start with core syntax and build up to a full-stack app with a REST API, a database and a web UI.

## Projects

| # | Project | What it does | Key concepts |
|---|---|---|---|
| 1 | [Grade_manager](Grade_manager/) | Console app to add students, validate marks and show grades and class statistics | Variables, lists, tuples, dictionaries, sets, functions, loops, `try/except`, f-strings, comprehensions |
| 2 | [PyAutoGUIBasic](PyAutoGUIBasic/) | Bot that reads a stock price from a web page and writes it into an Excel report | Desktop automation, keyboard and mouse control, clipboard, regular expressions, `pathlib`, `subprocess`, virtual environments |
| 3 | [PlaywrightBasic](PlaywrightBasic/) | Opens a live cricket score page, extracts the score and saves a screenshot | Browser automation, CSS selectors, locators, explicit waits, headed and headless modes, context managers (`with`) |
| 4 | [FASTAPI/fastapi_basic_app](FASTAPI/fastapi_basic_app/) | First web API with a welcome endpoint, a greeting endpoint and a health check | FastAPI, decorators, routes, path parameters, Uvicorn, Swagger docs |
| 5 | [Streamlit](Streamlit/) | The Grade Manager as a browser app | Streamlit widgets and forms, `session_state`, keeping logic separate from the UI, unit tests with pytest |
| 6 | [FASTAPI/fastapi_reference_project](FASTAPI/fastapi_reference_project/) | Task-management REST API with full create, read, update and delete (CRUD) | Layered architecture, SQLAlchemy ORM, Pydantic schemas, dependency injection, middleware, PUT vs PATCH, API tests |
| 7 | [QuizApplication](QuizApplication/) | A 10-question Python quiz with an API backend and a web frontend | Frontend/backend split, calling APIs with `requests`, input validation, set operations |
| 8 | [FastAPI_Streamlit_FullStack](FastAPI_Streamlit_FullStack/) | Student Grade Management System that stores data in a database | Full-stack app with Streamlit, FastAPI and SQLite, custom validators, CORS, environment-based config |

## Concepts at a glance

- **Python fundamentals:** Indentation defines code blocks, and variables have no type declarations. The built-in collections are list, tuple, dict and set. Comprehensions such as `[x * 2 for x in items]` build a new collection in a single expression.
- **Error handling:** `try / except / finally` catches problems like invalid input without crashing the program.
- **Modules and entry points:** Each `.py` file is a module that other files can import. The `if __name__ == "__main__":` check runs code only when the file is started directly, not when it's imported.
- **Automation:** PyAutoGUI controls the desktop through mouse and keyboard. Playwright controls a browser and finds page elements with selectors.
- **Web APIs:** FastAPI turns Python functions into HTTP endpoints. Type hints and Pydantic models validate requests automatically and generate interactive docs at `/docs`.
- **Databases:** SQLAlchemy maps Python classes to database tables, so the code works with objects instead of raw SQL.
- **Web UI:** Streamlit builds web pages from plain Python. The whole script reruns on every interaction, and `st.session_state` keeps data between those reruns.
- **Testing:** pytest runs any function named `test_*`. `@pytest.mark.parametrize` runs the same test with many different inputs.

## Learning path

```mermaid
flowchart LR
  A[Grade_manager] --> B[PyAutoGUIBasic]
  B --> C[PlaywrightBasic]
  C --> D[fastapi_basic_app]
  D --> E[Streamlit]
  E --> F[fastapi_reference_project]
  F --> G[QuizApplication]
  G --> H[FastAPI_Streamlit_FullStack]
```

## Getting started

Requirements: **Python 3.11+**. PyAutoGUIBasic also needs Windows, Google Chrome and Microsoft Excel.

```bash
git clone https://github.com/sivarajpsm/PythonBasics.git
cd PythonBasics/<project-folder>

python -m venv venv
venv\Scripts\activate            # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt  # if the project has one
```

Common run commands:

| Type of project | Command |
|---|---|
| Plain Python script | `python <file>.py` |
| FastAPI app | `uvicorn <module>:app --reload`, then open http://127.0.0.1:8000/docs. The module is `main` in fastapi_basic_app, `app.main` in fastapi_reference_project, `backend.main` in QuizApplication and `backend.app.main` in FastAPI_Streamlit_FullStack. |
| Streamlit app | `streamlit run <file>.py`, then open http://localhost:8501 |
| Tests | `python -m pytest -q` |

Each project folder has more details. Where a project has its own `README.md`, check it for exact commands.

## Tech stack

Python · FastAPI · Uvicorn · Pydantic · SQLAlchemy · SQLite · Streamlit · Playwright · PyAutoGUI · pandas · requests · pytest
