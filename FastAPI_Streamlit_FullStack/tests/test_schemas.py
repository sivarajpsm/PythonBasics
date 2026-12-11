import pytest
from pydantic import ValidationError
from backend.app.schemas import StudentCreate

def test_name_normalization():
    assert StudentCreate(name="  arun kumar ", mark=85).name == "Arun Kumar"

@pytest.mark.parametrize("name", ["", "Arun123", "Arun-Kumar", "Arun@"])
def test_invalid_names(name):
    with pytest.raises(ValidationError):
        StudentCreate(name=name, mark=85)

@pytest.mark.parametrize("mark", [-1, 101])
def test_invalid_marks(mark):
    with pytest.raises(ValidationError):
        StudentCreate(name="Arun", mark=mark)
