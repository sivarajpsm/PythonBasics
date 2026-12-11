"""Reusable business rules based on the supplied Week 1 Day 2 Grade Manager."""

MIN_MARK = 0
MAX_MARK = 100
GRADE_SCALE = ((90, "A"), (80, "B"), (70, "C"), (60, "D"), (0, "E"))


def is_valid_mark(mark):
    """Return True when mark is within the inclusive 0-100 range."""
    return MIN_MARK <= mark <= MAX_MARK


def get_grade(mark):
    """Return the grade for a validated mark using the original Day 2 algorithm."""
    for min_mark, grade in GRADE_SCALE:
        if mark >= min_mark:
            return grade


def validate_name(raw_name):
    """Return (Title_Case_name, None) or (None, validation_error).

    Preserves Day 2 rules: trim whitespace, reject empty names, permit only
    alphabetic characters and spaces, and enforce a 30-character maximum.
    """
    name = raw_name.strip()
    if name == "":
        return None, "Name cannot be empty. Please enter a student name."
    if not name.replace(" ", "").isalpha():
        return None, "Name should contain letters and spaces only."
    if len(name) > 30:
        return None, "Name is too long. Maximum length is 30 characters."
    return name.title(), None


def is_duplicate_name(name, students):
    """Check existing names case-insensitively; duplicates remain permitted."""
    return any(
        info["name"].lower() == name.lower()
        for info in students.values()
    )


def calculate_stats(students):
    """Return (average, highest, lowest); raise ValueError for no students."""
    if not students:
        raise ValueError("Cannot calculate class statistics without students.")
    marks = [info["mark"] for info in students.values()]
    return sum(marks) / len(marks), max(marks), min(marks)
