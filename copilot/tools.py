from sqlalchemy.orm import Session

from course.models import Course
from teacher.models import Teacher


def list_courses(db: Session) -> list[dict]:
    courses = db.query(Course).all()
    return [
        {
            "id": course.id,
            "name": course.name,
            "description": course.description,
            "credits": course.credits,
            "teacher_id": course.teacher_id,
        }
        for course in courses
    ]


def get_courses_by_teacher(db: Session, teacher_id: int) -> dict:
    teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if not teacher:
        return {
            "found": False,
            "teacher_id": teacher_id,
            "courses": [],
            "message": "Teacher not found",
        }

    courses = db.query(Course).filter(Course.teacher_id == teacher_id).all()
    return {
        "found": True,
        "teacher_id": teacher.id,
        "teacher_name": teacher.name,
        "courses": [
            {
                "id": course.id,
                "name": course.name,
                "description": course.description,
                "credits": course.credits,
            }
            for course in courses
        ],
    }


def get_course_count(db: Session) -> dict:
    total_courses = db.query(Course).count()
    return {"total_courses": total_courses}