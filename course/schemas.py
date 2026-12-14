from pydantic import BaseModel, ConfigDict


class CourseCreate(BaseModel):
    name: str
    credits: float
    description: str | None = None


class CourseResponse(BaseModel):
    id: int
    name: str
    credits: float
    description: str | None = None

    model_config = ConfigDict(from_attributes=True)