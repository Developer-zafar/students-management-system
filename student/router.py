from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from database import get_db
from exceptions import StudentNotFoundException
from student.models import Student
from student.schemas import StudentCreate, StudentResponse

router = APIRouter(prefix="/students", tags=["Students"])


@router.get("/", response_model=list[StudentResponse])
def get_students(db: Session = Depends(get_db)):
    return db.query(Student).all()


@router.post("/", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
def create_student(payload: StudentCreate, db: Session = Depends(get_db)):
    student = Student(**payload.model_dump())
    db.add(student)
    db.commit()
    db.refresh(student)
    return student

@router.get("/name/{student_name}", response_model=StudentResponse)
def get_student_by_name(student_name: str, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.name == student_name).first()
    if not student:
        raise StudentNotFoundException(student_name)
    return student
@router.get("/{student_id}", response_model=StudentResponse)
def get_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise StudentNotFoundException(student_id)
    return student

@router.put("/{student_id}", response_model=StudentResponse)
def update_student(student_id: int, payload: StudentCreate, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise StudentNotFoundException(student_id)
    for key, value in payload.model_dump().items():
        setattr(student, key, value)
    db.commit()
    db.refresh(student)
    return student
@router.delete("/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise StudentNotFoundException(student_id)
    db.delete(student)
    db.commit()
    return None