from pydantic import BaseModel, Field, field_validator

class StudentCreate(BaseModel):
    name: str = Field(min_length=1, max_length=30)
    mark: int = Field(ge=0, le=100)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Student name cannot be empty.")
        if not value.replace(" ", "").isalpha():
            raise ValueError("Name should contain letters and spaces only.")
        return value.title()

class StudentUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=30)
    mark: int | None = Field(default=None, ge=0, le=100)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("Student name cannot be empty.")
        if not value.replace(" ", "").isalpha():
            raise ValueError("Name should contain letters and spaces only.")
        return value.title()

class StudentResponse(BaseModel):
    id: int
    name: str
    mark: int
    grade: str
