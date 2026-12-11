"""
Streamlit Student Grade Manager — Week 1 Day 4 Assignment 2.

The UI is kept separate from grade_manager_logic.py so Day 2 business rules
can be reused and tested independently of Streamlit.
Run: streamlit run grade_app.py
"""
import streamlit as st

from grade_manager_logic import (
    GRADE_SCALE, MAX_MARK, MIN_MARK, calculate_stats, get_grade,
    is_duplicate_name, is_valid_mark, validate_name,
)

# STEP 1: Configure page before issuing other Streamlit commands.
st.set_page_config(page_title="Student Grade Manager", page_icon="🎓", layout="wide")

# STEP 2: Initialize per-browser-session state only when keys are absent.
# Dictionary keys are unique student IDs, matching the Day 2 data structure.
if "students" not in st.session_state:
    st.session_state.students = {}
if "next_student_id" not in st.session_state:
    st.session_state.next_student_id = 1
if "form_message" not in st.session_state:
    st.session_state.form_message = None

# STEP 3: Render page heading and make the grading thresholds visible.
st.title("🎓 Student Grade Manager")
st.write("Add student records, validate marks and names, and review class performance.")
with st.expander("View grading scale"):
    st.write(" | ".join(f"{minimum}+ : {grade}" for minimum, grade in GRADE_SCALE))
    st.caption("Marks must be whole numbers from 0 to 100, inclusive.")

# STEP 4: Collect the name and mark as one form submission.
st.subheader("Add Student")
with st.form("add_student_form", clear_on_submit=True):
    name_input = st.text_input(
        "Student name",
        max_chars=100,
        help="Letters and spaces only; maximum 30 characters after trimming.",
        placeholder="e.g. Arun Kumar",
    )
    mark_input = st.number_input(
        "Mark",
        value=MIN_MARK,
        step=1,
        help=(
            f"Enter a whole number. The valid range is {MIN_MARK} to "
            f"{MAX_MARK}, inclusive. Values outside this range will show an error."
        ),
    )
    submitted = st.form_submit_button("Add Student", type="primary")

# STEP 5: Validate and process the submitted values.
if submitted:
    clean_name, name_error = validate_name(name_input)
    if name_error:
        st.session_state.form_message = ("error", name_error)
    elif not is_valid_mark(mark_input):
        # Defensive business-rule validation in addition to widget constraints.
        st.session_state.form_message = (
            "error", f"Mark must be between {MIN_MARK} and {MAX_MARK}, inclusive."
        )
    else:
        students = st.session_state.students
        duplicate = is_duplicate_name(clean_name, students)
        student_id = st.session_state.next_student_id

        # Store each student by ID; duplicate names cannot overwrite each other.
        students[student_id] = {
            "name": clean_name,
            "mark": int(mark_input),
            "grade": get_grade(int(mark_input)),
        }
        st.session_state.next_student_id += 1

        # Day 2 behavior: warn about duplicate names, but still add the student.
        if duplicate:
            st.session_state.form_message = (
                "warning",
                f"'{clean_name}' already exists. Added as a separate student "
                f"with ID {student_id}.",
            )
        else:
            st.session_state.form_message = (
                "success", f"{clean_name} added successfully. Student ID: {student_id}."
            )

# STEP 6: Display the last submission result; state preserves it across reruns.
if st.session_state.form_message:
    message_type, message_text = st.session_state.form_message
    if message_type == "error":
        st.error(message_text)
    elif message_type == "warning":
        st.warning(message_text)
    else:
        st.success(message_text)

# STEP 7: Display records and protect calculations when the collection is empty.
students = st.session_state.students
st.divider()
st.subheader("Student Results")
if not students:
    st.info("No students added yet. Add a student using the form above.")
else:
    # Build table rows with the student ID as well as the Day 2 fields.
    table_rows = [
        {
            "Student ID": student_id,
            "Name": info["name"],
            "Mark": info["mark"],
            "Grade": get_grade(info["mark"]),
        }
        for student_id, info in students.items()
    ]
    st.dataframe(table_rows, use_container_width=True, hide_index=True)

    # STEP 8: Calculate and display class performance.
    average, highest, lowest = calculate_stats(students)
    st.subheader("Class Performance")
    average_col, highest_col, lowest_col = st.columns(3)
    average_col.metric("Average", f"{average:.1f}")
    highest_col.metric("Highest", highest)
    lowest_col.metric("Lowest", lowest)
    st.caption(f"Total students: {len(students)}")

# STEP 9: Document validation rules inside the UI for quick reference.
with st.expander("Student validation rules"):
    st.markdown(
        "- Name cannot be empty or whitespace only.\n"
        "- Letters and ordinary spaces only; digits and punctuation are rejected.\n"
        "- Maximum 30 characters after trimming; valid names use Title Case.\n"
        "- Marks are whole numbers from 0 to 100, inclusive.\n"
        "- Duplicate names are allowed and receive different student IDs."
    )
