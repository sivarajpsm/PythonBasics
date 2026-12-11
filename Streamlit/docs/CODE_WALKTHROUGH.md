# Code Walkthrough — Streamlit Student Grade Manager

## 1. Why two modules?

`grade_manager_logic.py` contains the business rules and has no Streamlit dependency. `grade_app.py` handles the browser UI and session state. This separation makes the same validation and grade rules reusable from a terminal app, Streamlit, tests, or another interface.

.NET analogy: the logic module has a role similar to a separate business-logic class library referenced by a UI project.

## 2. `grade_manager_logic.py`

### Constants

`MIN_MARK`, `MAX_MARK`, and `GRADE_SCALE` are carried over from Day 2. The grading tuple is ordered from the highest threshold to the lowest.

### `is_valid_mark(mark)`

Uses the chained comparison `MIN_MARK <= mark <= MAX_MARK`. Both 0 and 100 are valid. Conceptually this is the C# condition `mark >= MIN_MARK && mark <= MAX_MARK`.

### `get_grade(mark)`

The Day 2 loop is preserved:

```python
for min_mark, grade in GRADE_SCALE:
    if mark >= min_mark:
        return grade
```

The first matching threshold determines the grade. The caller validates the mark before calling this function.

### `validate_name(raw_name)`

Returns `(normalized_name, None)` for valid input or `(None, error_message)` for invalid input. It performs the Day 2 checks in order: trim, reject empty, allow only letters and spaces, enforce maximum length 30, and return Title Case.

`name.replace(" ", "").isalpha()` is intentionally retained as the character rule. It rejects digits and punctuation, including hyphens and apostrophes.

### `is_duplicate_name(name, students)`

Uses `any()` to compare existing names case-insensitively. It detects duplicates but does not reject them, matching Day 2 behavior. The UI displays a warning and stores the record under a new ID.

### `calculate_stats(students)`

Raises `ValueError` for an empty dictionary. Otherwise it extracts marks and returns average, maximum and minimum. The Streamlit page calls it only when students exist.

## 3. `grade_app.py`

### Imports

`streamlit as st` imports the UI framework. The functions and constants imported from `grade_manager_logic` are the shared Day 2 rules.

### Page configuration

`st.set_page_config()` sets the tab title, icon and wide layout. It is the first Streamlit command.

### Session state

The `students` dictionary, `next_student_id`, and last form message are initialized only if absent. Streamlit reruns the script after interactions; these session-state values survive reruns for the current browser session.

This is not durable database storage.

### Form controls

`st.form()` groups the name and mark controls. `st.text_input()` captures the name. `st.number_input()` restricts the normal UI value to 0–100 with step 1. `st.form_submit_button()` triggers processing.

### Submission and validation

On submission:
1. `validate_name()` trims and validates the name.
2. `is_valid_mark()` independently checks the mark range.
3. `is_duplicate_name()` detects an existing name.
4. A new integer ID is read from session state.
5. A student dictionary is created with name, mark and grade.
6. The dictionary is stored under that ID.
7. The ID counter is incremented.
8. The app stores a success or duplicate warning message.

Duplicate names are permitted and receive distinct IDs, just as in Day 2.

### Results and statistics

When no students exist, the app displays an informational message. Otherwise it builds table rows, displays the table with `st.dataframe()`, calculates statistics, and displays three metrics with `st.columns()` and `st.metric()`.

## 4. Test file

`tests/test_grade_logic.py` uses pytest parameterization to test:
- Valid and invalid mark boundaries.
- Grade threshold boundaries.
- Valid name trimming and Title Case.
- Empty and whitespace-only names.
- Digits and punctuation.
- Exact 30-character and 31-character names.
- Case-insensitive duplicate detection.
- Statistics and empty input protection.

Run `pytest -v` from the project root. These tests verify business logic; they do not automate the browser UI.

## 5. Full execution lifecycle

1. Streamlit imports the page.
2. Page configuration and session state initialization run.
3. The form is rendered.
4. User enters name and mark and submits.
5. Streamlit reruns the script while retaining session state.
6. The shared logic module validates the input.
7. Duplicate detection runs; duplicates are warned about but allowed.
8. The student is stored under a new ID.
9. The table and class metrics are rendered from the updated dictionary.
