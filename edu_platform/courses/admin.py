from django.contrib import admin
from .models import Course, Enrolment, Lesson, Profile


admin.site.register(Course)
admin.site.register(Lesson)
admin.site.register(Profile)


@admin.register(Enrolment)
class EnrolmentAdmin(admin.ModelAdmin):
    list_display = ["student", "course", "is_active", "created_at"]
    list_filter = ["is_active", "course"]
    search_fields = ["student__username", "course__title"]
