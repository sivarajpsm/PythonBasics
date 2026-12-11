import pytest

from grade_manager_logic import (
    calculate_stats, get_grade, is_duplicate_name, is_valid_mark, validate_name
)


@pytest.mark.parametrize("mark", [0, 1, 59, 60, 69, 70, 79, 80, 89, 90, 99, 100])
def test_valid_marks_including_boundaries(mark):
    assert is_valid_mark(mark)


@pytest.mark.parametrize("mark", [-1, 101, -100, 1000])
def test_invalid_marks(mark):
    assert not is_valid_mark(mark)


@pytest.mark.parametrize(
    ("mark", "grade"),
    [(0, "E"), (59, "E"), (60, "D"), (70, "C"), (80, "B"), (90, "A"), (100, "A")],
)
def test_grade_boundaries(mark, grade):
    assert get_grade(mark) == grade


@pytest.mark.parametrize(
    ("raw", "expected"),
    [("siva", "Siva"), ("  arun kumar  ", "Arun Kumar"), ("MARY JANE", "Mary Jane")],
)
def test_valid_names(raw, expected):
    name, error = validate_name(raw)
    assert name == expected
    assert error is None


@pytest.mark.parametrize(
    ("raw", "message"),
    [
        ("", "cannot be empty"), ("   ", "cannot be empty"),
        ("R2D2", "letters and spaces only"), ("123", "letters and spaces only"),
        ("Anne-Marie", "letters and spaces only"), ("John_Doe", "letters and spaces only"),
        ("A" * 31, "Maximum length is 30"),
    ],
)
def test_invalid_names(raw, message):
    name, error = validate_name(raw)
    assert name is None
    assert message in error


def test_name_length_of_exactly_30_is_valid():
    name, error = validate_name("A" * 30)
    assert name == "A" * 30
    assert error is None


def test_duplicate_names_are_detected_case_insensitively():
    students = {1: {"name": "Siva", "mark": 90}}
    assert is_duplicate_name("siva", students)
    assert not is_duplicate_name("Arun", students)


def test_statistics():
    students = {
        1: {"name": "A", "mark": 90},
        2: {"name": "B", "mark": 60},
        3: {"name": "C", "mark": 75},
    }
    assert calculate_stats(students) == (75, 90, 60)


def test_statistics_reject_empty_students():
    with pytest.raises(ValueError):
        calculate_stats({})
