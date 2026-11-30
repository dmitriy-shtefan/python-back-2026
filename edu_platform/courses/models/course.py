from django.db import models
from django.conf import settings
import datetime

class Course(models.Model):
    title = models.CharField(max_length=128)
    description = models.TextField(blank=True)
    lessons_number = models.IntegerField()

    is_active = models.BooleanField(default=True)

    start_date = models.DateField(default=datetime.date.today)

    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='teacher_courses',
        null=True,
        blank=True
    )

    updated_at = models.DateTimeField(auto_now=True)   # оновлення дати та часу при кожній зміні курсу
    created_at = models.DateTimeField(auto_now_add=True)   # при створенні курсу зберегти дату та час

    def __str__(self):
        return self.title