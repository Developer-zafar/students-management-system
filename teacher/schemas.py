from pydantic import BaseModel, ConfigDict, field_validator

class TeacherCreate(BaseModel):
    name: str
    email: str
    subject: str

    @field_validator("email")
    @classmethod
    def validate_email(cls, v):
        if "@" not in v:
            raise ValueError("Invalid email address")
        return v

class TeacherResponse(TeacherCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)