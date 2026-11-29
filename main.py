from fastapi import FastAPI

from database import Base, engine
from student import models as student_models  # noqa: F401 - ensure table is registered
from student.router import router as student_router
from teacher import models as teacher_models  # noqa: F401 - ensure table is registered
from teacher.router import router as teacher_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Students Management System")

app.include_router(student_router)
app.include_router(teacher_router)


@app.get("/")
def root() -> dict[str, str]:
    return {"status": "running"}