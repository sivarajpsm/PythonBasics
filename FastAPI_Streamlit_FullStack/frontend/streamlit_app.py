import os
import requests
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Student Grade Manager", page_icon="🎓", layout="wide")
st.title("🎓 Student Grade Manager")
st.caption("Streamlit + FastAPI + SQLite")
DEFAULT_API = os.getenv("API_BASE_URL", "http://127.0.0.1:8000/api")
if "api_url" not in st.session_state:
    st.session_state.api_url = DEFAULT_API
if "notice" not in st.session_state:
    st.session_state.notice = None

def api(method, path, **kwargs):
    """HTTP client helper: call FastAPI and surface useful errors."""
    try:
        response = requests.request(method, st.session_state.api_url.rstrip("/") + path,
                                    timeout=8, **kwargs)
        if response.status_code >= 400:
            try:
                detail = response.json().get("detail", response.text)
            except ValueError:
                detail = response.text
            raise RuntimeError(f"API error ({response.status_code}): {detail}")
        return response.json() if response.content else {}
    except requests.RequestException as exc:
        raise RuntimeError("Cannot connect to FastAPI. Start the backend first.") from exc

with st.sidebar:
    st.header("Backend connection")
    st.text_input("API base URL", key="api_url")
    if st.button("Check backend health"):
        try:
            r = requests.get(st.session_state.api_url.replace("/api", "/health"), timeout=5)
            r.raise_for_status()
            st.success("Backend is healthy.")
        except requests.RequestException:
            st.error("Backend is unavailable.")

tabs = st.tabs(["➕ Add Student", "📋 Student Records", "📊 Statistics"])
with tabs[0]:
    st.subheader("Add a student")
    with st.form("add_student", clear_on_submit=True):
        name = st.text_input("Student name", max_chars=30)
        mark = st.number_input("Mark (0–100)", min_value=0, max_value=100, value=0, step=1)
        submitted = st.form_submit_button("Add Student", type="primary")
    if submitted:
        try:
            item = api("POST", "/students", json={"name": name, "mark": int(mark)})
            st.success(f"{item['name']} added. Grade: {item['grade']}")
        except RuntimeError as exc:
            st.error(str(exc))

with tabs[1]:
    st.subheader("Student records")
    search = st.text_input("Search by name")
    try:
        rows = api("GET", "/students", params={"search": search} if search else {})
        if rows:
            frame = pd.DataFrame(rows)[["id", "name", "mark", "grade"]]
            frame.columns = ["ID", "Name", "Mark", "Grade"]
            st.dataframe(frame, use_container_width=True, hide_index=True)
            st.caption("Duplicate names are allowed; each record has its own ID.")
            labels = {f"{x['id']} — {x['name']} ({x['mark']})": x for x in rows}
            chosen = labels[st.selectbox("Choose a student to edit or delete", list(labels))]
            left, right = st.columns(2)
            with left:
                with st.form("edit_student"):
                    new_name = st.text_input("Student name", chosen["name"])
                    new_mark = st.number_input("Mark", 0, 100, int(chosen["mark"]), 1)
                    save = st.form_submit_button("Save changes")
                if save:
                    try:
                        api("PATCH", f"/students/{chosen['id']}", json={"name": new_name, "mark": int(new_mark)})
                        st.success("Student updated.")
                        st.rerun()
                    except RuntimeError as exc:
                        st.error(str(exc))
            with right:
                st.write(f"Delete **{chosen['name']}**?")
                if st.button("Delete selected student"):
                    try:
                        api("DELETE", f"/students/{chosen['id']}")
                        st.success("Student deleted.")
                        st.rerun()
                    except RuntimeError as exc:
                        st.error(str(exc))
        else:
            st.info("No students found. Add your first student.")
    except RuntimeError as exc:
        st.error(str(exc))

with tabs[2]:
    st.subheader("Class performance")
    try:
        stats = api("GET", "/statistics")
        a, b, c, d = st.columns(4)
        a.metric("Students", stats["student_count"])
        b.metric("Average", f'{stats["average"]:.2f}')
        c.metric("Highest", "—" if stats["highest"] is None else stats["highest"])
        d.metric("Lowest", "—" if stats["lowest"] is None else stats["lowest"])
        if stats["student_count"] == 0:
            st.info("Statistics appear after adding students.")
    except RuntimeError as exc:
        st.error(str(exc))
