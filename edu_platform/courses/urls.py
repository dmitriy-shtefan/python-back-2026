from django.urls import path
from . import views
from . import api_views

urlpatterns = [
    path("", views.index, name="index"),
    path("about/", views.AboutView.as_view(), name="about"),
    path("profile/", views.profile, name="profile"),
    path("courses_list/", views.courses_list, name="courses_list"),
    path("courses/<int:pk>/", views.course_details, name="course_details"),
    path("contacts/", views.contacts, name="contacts"),
    path("lessons/<int:lesson_id>/", views.lesson_detail, name="lesson_detail"),
    path("100/", views.course_100, name="course_100"),
    path("old-contacts/", views.old_contacts, name="old_contacts"),
    path("ask_teacher/", views.ask_teacher, name="ask_teacher"),
    path("enroll/", views.enroll_course, name="enroll_course"),
    path("courses/<int:pk>/enroll/", views.enroll_course, name="course_enrolment"),
    path("courses/<int:pk>/lessons/new/", views.lesson_create, name="lesson_create"),
    path("my-courses/", views.my_courses, name="my_courses"),
    path("teacher/dashboard/", views.teacher_dashboard, name="teacher_dashboard"),
    path("courses/create/", views.course_create, name="course_create"),

    # REST API URLS
    path("api/courses/", api_views.courses_list, name="courses_list_api"),
]
