import pytest
from backend.app.services.grade_service import get_grade, is_valid_mark

@pytest.mark.parametrize("mark,grade", [(0,"E"),(59,"E"),(60,"D"),(69,"D"),(70,"C"),
                                        (79,"C"),(80,"B"),(89,"B"),(90,"A"),(100,"A")])
def test_grade_boundaries(mark, grade):
    assert get_grade(mark) == grade

@pytest.mark.parametrize("mark", [-1, 101])
def test_invalid_marks(mark):
    assert not is_valid_mark(mark)
    with pytest.raises(ValueError):
        get_grade(mark)
