from django.conf import settings
from django.db import models


class Profile(models.Model):
    ROLE_STUDENT = "student"
    ROLE_TEACHER = "teacher"

    ROLE_CHOICES = [
        (ROLE_STUDENT, "student"),
        (ROLE_TEACHER, "teacher"),
    ]


    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile"
    )

    role = models.CharField(max_length=10, choices=ROLE_CHOICES)

    def __str__(self):
        return f"{self.user.username}: {self.role}"