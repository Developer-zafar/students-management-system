from pydantic import BaseModel, ConfigDict, field_validator


class StudentCreate(BaseModel):
    student_code: str
    name: str
    email: str | None = None
    marks: float | None = None

    @field_validator("student_code")
    @classmethod
    def validate_student_code(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("student_code khali nahi ho sakta")
        return v

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("name khali nahi ho sakta")
        return v


class StudentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    student_code: str
    name: str
    email: str | None = None
    marks: float | None = None