MIN_MARK, MAX_MARK = 0, 100
GRADE_SCALE = ((90, "A"), (80, "B"), (70, "C"), (60, "D"), (0, "E"))

def is_valid_mark(mark: int) -> bool:
    """Validate the inclusive 0-100 mark range."""
    return MIN_MARK <= mark <= MAX_MARK

def get_grade(mark: int) -> str:
    """Apply the Day 2 assignment grading scale."""
    if not is_valid_mark(mark):
        raise ValueError("Mark must be between 0 and 100.")
    for minimum, grade in GRADE_SCALE:
        if mark >= minimum:
            return grade
    return "E"
