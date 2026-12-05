from pydantic import BaseModel


class Course(BaseModel):
    title: str
    level: str
    hours: int