from fastapi import FastAPI

from auth import models as auth_models  # noqa: F401 - ensure table is registered
from auth.router import router as auth_router
from course import models as course_models  # noqa: F401 - ensure table is registered
from course.router import router as course_router
from database import Base, engine
from student import models as student_models  # noqa: F401 - ensure table is registered
from student.router import router as student_router
from teacher import models as teacher_models  # noqa: F401 - ensure table is registered
from teacher.router import router as teacher_router
from copilot.router import router as copilot_router

# Baqi app.include_router(...) lines ke neeche:

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Smart Academy Copilot")
app.include_router(copilot_router)
app.include_router(auth_router)
app.include_router(student_router)
app.include_router(teacher_router)
app.include_router(course_router)


@app.get("/")
def root() -> dict[str, str]:
    return {"status": "running"}