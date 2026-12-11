# Streamlit Student Grade Manager — Complete Reference

**Week 1 · Day 4 · Assignment 2**

This project rebuilds the supplied Day 2 terminal Grade Manager as a Streamlit browser application. The Day 2 file is the source of truth for validation and grading behavior.

## 1. Day 2 rules retained

| Rule | Behavior |
|---|---|
| Marks | Whole numbers from 0 to 100, inclusive |
| Empty name | Rejected |
| Name characters | Alphabetic characters and ordinary spaces only |
| Name length | Maximum 30 characters after trimming |
| Name formatting | Trim whitespace, then Title Case |
| Duplicate names | Warn, but still add a separate record |
| Student identity | Unique integer ID, not name |
| Grades | A: 90+, B: 80+, C: 70+, D: 60+, E: 0+ |
| Empty results | Show message; do not calculate statistics |

The supplied Day 2 `get_grade()` algorithm and grading thresholds are preserved. Name validation intentionally rejects hyphens, apostrophes, digits and punctuation because the original implementation uses `name.replace(" ", "").isalpha()`.

## 2. Project structure

```text
streamlit-grade-manager/
├── grade_app.py
├── grade_manager_logic.py
├── requirements.txt
├── README.md
├── .gitignore
├── docs/
│   └── CODE_WALKTHROUGH.md
└── tests/
    └── test_grade_logic.py
```

`grade_manager_logic.py` contains reusable business rules; `grade_app.py` contains Streamlit UI and session state. Tests exercise the logic without launching a browser.

## 3. Architecture and flow

```mermaid
flowchart TD
    A[Browser user] --> B[Streamlit UI: grade_app.py]
    B --> C[Form submission]
    C --> D[grade_manager_logic.py]
    D --> E[Name validation]
    D --> F[Mark validation]
    D --> G[Grade and duplicate checks]
    B --> H[st.session_state student dictionary]
    H --> I[Student results table]
    H --> J[Average / Highest / Lowest]
    D --> B
```

## 4. Prerequisites

- Python 3.10 or later
- VS Code or another Python editor
- Git, if committing the project

Check Python:

```powershell
py --version
```

## 5. Setup

Open a terminal in the folder containing `requirements.txt`.

### Windows PowerShell

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell activation is blocked, use Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Verify:

```bash
python -m pip show streamlit pytest
```

## 6. Run the application

```bash
streamlit run grade_app.py
```

If the command is unavailable:

```bash
python -m streamlit run grade_app.py
```

Open the local URL printed in the terminal, normally `http://localhost:8501`. Stop the server with `Ctrl+C`.

## 7. Corner-case behavior

| Scenario | Expected behavior |
|---|---|
| Empty or whitespace-only name | Reject |
| Leading/trailing spaces | Trim |
| `arun kumar` | Accept as `Arun Kumar` |
| `R2D2`, `123` | Reject |
| `Anne-Marie`, `John_Doe` | Reject punctuation |
| Name length 30 | Accept |
| Name length 31 | Reject |
| Mark 0 | Accept, grade E |
| Mark 100 | Accept, grade A |
| Mark -1 or 101 | Reject |
| Duplicate name with different case | Warn and still add with a new ID |
| No students | Show empty-state message; no stats |
| Multiple same-name students | Keep separate dictionary entries by ID |

The numeric widget constrains normal UI entry to 0–100 and step 1. The app also calls `is_valid_mark()` before saving, keeping the business rule outside the UI widget.

## 8. Important design: reuse Day 2 logic

The Streamlit page imports these functions from `grade_manager_logic.py`:

- `is_valid_mark(mark)`
- `get_grade(mark)`
- `validate_name(raw_name)`
- `is_duplicate_name(name, students)`
- `calculate_stats(students)`

This prevents business rules from being duplicated in the UI and makes them independently testable.

## 9. Session state and student IDs

Records are stored in `st.session_state.students` as a dictionary keyed by student ID:

```python
{
    1: {"name": "Siva", "mark": 92, "grade": "A"},
    2: {"name": "Siva", "mark": 65, "grade": "D"}
}
```

This preserves the Day 2 design: names are not dictionary keys, because duplicate names are allowed. Streamlit reruns the script after interactions; session state retains records across reruns in the current browser session. It is not permanent database storage.

## 10. .NET concept mapping

| Python / Streamlit | C# / .NET analogy |
|---|---|
| `grade_manager_logic.py` | Business logic class library |
| `def` | Method |
| Tuple | Value tuple |
| Dictionary keyed by ID | `Dictionary<int, Student>` |
| `strip()` | `Trim()` |
| `any()` | LINQ `Any()` |
| List comprehension | LINQ `Select()` |
| `sum`, `len`, `max`, `min` | LINQ aggregate methods |
| `st.session_state` | Session-associated state; not an exact equivalent of a particular ASP.NET Core state mechanism |
| `st.form()` | UI form and submit interaction |
| `st.metric()` | Dashboard KPI component |

## 11. Run automated tests

```bash
pytest -v
```

Tests cover mark boundaries, grade thresholds, name normalization, empty names, digits, punctuation, 30/31-character boundaries, duplicate detection, statistics, and empty-statistics protection. These are business-logic tests, not browser UI tests.

## 12. Git commit

```bash
git add grade_app.py grade_manager_logic.py README.md requirements.txt docs/ tests/ .gitignore
git commit -m "Build validated Streamlit student grade manager"
```

If the repository already exists, do not run `git init` again.

## 13. Troubleshooting

| Issue | Resolution |
|---|---|
| Cannot import `grade_manager_logic` | Run Streamlit from the project root where both Python files are located |
| Streamlit command not found | Activate `.venv`, install requirements, or use `python -m streamlit` |
| Port 8501 busy | `streamlit run grade_app.py --server.port 8502` |
| Records disappear | Confirm `st.session_state.students` is used; remember state is session-scoped |
| Tests cannot import module | Run pytest from the project root with the virtual environment active |

## 14. Further reading

- [Streamlit documentation](https://docs.streamlit.io/)
- [Streamlit forms](https://docs.streamlit.io/develop/concepts/architecture/forms)
- [Streamlit session state](https://docs.streamlit.io/develop/api-reference/caching-and-state/st.session_state)
- [Python string methods](https://docs.python.org/3/library/stdtypes.html#string-methods)
- [pytest documentation](https://docs.pytest.org/)

See [`docs/CODE_WALKTHROUGH.md`](docs/CODE_WALKTHROUGH.md) for the detailed file-by-file explanation.
