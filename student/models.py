from sqlalchemy import Column, Integer, String, Float
from database import Base
class Student(Base):
    __tablename__ = "students"
    
    id = Column(Integer, primary_key=True, index=True)
    student_code = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(120), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    marks = Column(Float, nullable=False)