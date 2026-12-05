from typing import Literal
from pydantic import BaseModel, Field, field_validator, EmailStr


class Author(BaseModel):
    name: str
    email: EmailStr


class CourseBase(BaseModel):
    title: str = Field(min_length=5, max_length=50)
    level: Literal["beginner", "intermediate", "advanced"] = "beginner"
    hours: int = Field(default=4, ge=0)
    author: Author

    @field_validator("title")
    @classmethod
    def clean_title(cls, v: str) -> str:
        return v.strip().title()



class Course(CourseBase):
    id: int
