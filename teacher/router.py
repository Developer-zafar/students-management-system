from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user, require_role
from auth.models import User
from database import get_db
from teacher.models import Teacher
from teacher.schemas import TeacherCreate, TeacherResponse

router = APIRouter(prefix="/teachers", tags=["Teachers"])


@router.get("/", response_model=list[TeacherResponse])
def get_teachers(
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin", "teacher")),
):
    return db.query(Teacher).all()


@router.post("/", response_model=TeacherResponse, status_code=status.HTTP_201_CREATED)
def create_teacher(
    payload: TeacherCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    teacher = Teacher(**payload.model_dump())
    db.add(teacher)
    db.commit()
    db.refresh(teacher)
    return teacher


@router.get("/name/{teacher_name}", response_model=TeacherResponse)
def get_teacher_by_name(
    teacher_name: str,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin", "teacher")),
):
    teacher = db.query(Teacher).filter(Teacher.name == teacher_name).first()
    if not teacher:
        raise HTTPException(status_code=404, detail=f"Teacher '{teacher_name}' not found")
    return teacher


@router.get("/{teacher_id}", response_model=TeacherResponse)
def get_teacher(
    teacher_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role not in {"admin", "teacher"}:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied",
        )

    teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if not teacher:
        raise HTTPException(status_code=404, detail=f"Teacher with id {teacher_id} not found")
    return teacher


@router.put("/{teacher_id}", response_model=TeacherResponse)
def update_teacher(
    teacher_id: int,
    payload: TeacherCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if not teacher:
        raise HTTPException(status_code=404, detail=f"Teacher with id {teacher_id} not found")
    for key, value in payload.model_dump().items():
        setattr(teacher, key, value)
    db.commit()
    db.refresh(teacher)
    return teacher


@router.delete("/{teacher_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_teacher(
    teacher_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_role("admin")),
):
    teacher = db.query(Teacher).filter(Teacher.id == teacher_id).first()
    if not teacher:
        raise HTTPException(status_code=404, detail=f"Teacher with id {teacher_id} not found")
    db.delete(teacher)
    db.commit()
    return None