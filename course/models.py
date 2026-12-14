from sqlalchemy import Column, Float, Integer, String
from database import Base


class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), index=True, nullable=False)
    description = Column(String(500))
    credits = Column(Float, nullable=False)