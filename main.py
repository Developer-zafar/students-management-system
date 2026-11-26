from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

class Student(BaseModel):
    id: int
    name: str
    marks: int

app = FastAPI()
students = [Student(id=1, name="Ali", marks=85)]

@app.get("/students/search")
def search_students(name: str):
    matches = []
    for student in students:
        if name.lower() in student.name.lower():
            matches.append(student)
    if not matches:
        raise HTTPException(status_code=404, detail="No students found with the given name")
    return matches
@app.get("/students/{student_id}")
def get_student(student_id: int):
    for student in students:
        if student.id == student_id:
            return student
    raise HTTPException(status_code=404, detail="Student not found")

@app.post("/students")
def add_student(student: Student):
    for existing_student in students:
        if existing_student.id == student.id:
            raise HTTPException(status_code=400, detail="Student with this ID already exists")
    students.append(student)
    return {"message": "Student added successfully", "student": student}

@app.put("/students/{student_id}")
def update_student(student_id: int, updated_student: Student):
    for index, student in enumerate(students):
        if student.id == student_id:
            students[index] = updated_student
            return {"message": "Student updated successfully", "student": updated_student}
    raise HTTPException(status_code=404, detail="Student not found")

@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    for index, student in enumerate(students):
        if student.id == student_id:
            del students[index]
            return {"message": "Student deleted successfully"}
    raise HTTPException(status_code=404, detail="Student not found")