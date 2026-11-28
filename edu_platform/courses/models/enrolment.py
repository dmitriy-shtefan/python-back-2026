from django.conf import settings
from django.db import models

from .course import Course


class Enrolment(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrolments")
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="enrolments")

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["student", "course"],
                condition=models.Q(is_active=True),
                name="unique_active_course_enrolment",
            ),
        ]

    def __str__(self):
        return f"{self.student.username} -> {self.course.title}"
