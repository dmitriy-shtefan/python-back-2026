from fastapi import APIRouter, HTTPException, status
from ..data import courses
from ..schemas import Course, CourseBase

router = APIRouter()

@router.get("/", response_model=list[Course])
def courses_list():
    return courses


@router.get("/{course_id}", response_model=Course)
def courses_detail(course_id: int):
    for course in courses:
        if course['id'] == course_id:
            return course

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")


@router.post("/", response_model=Course)
def courses_create(course: CourseBase):

    new_course = {
        "id": len(courses) + 1,
        "title": course.title,
        "level": course.level,
        "hours": course.hours,
        "author": course.author,
    }
    courses.append(new_course)

    return new_course