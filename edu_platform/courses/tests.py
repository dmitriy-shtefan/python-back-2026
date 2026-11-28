from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse

from .models import Course, Enrolment, Lesson


class CourseFlowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.student = get_user_model().objects.create_user(username="student")
        cls.other_student = get_user_model().objects.create_user(username="another-student")
        cls.course = Course.objects.create(title="Django", lessons_number=5)
        cls.other_course = Course.objects.create(title="Python", lessons_number=5)
        cls.closed_course = Course.objects.create(
            title="HTML",
            lessons_number=5,
            is_active=False,
        )

    def test_course_enrolment_login_redirect_follows_original_page(self):
        url = reverse("course_enrolment", args=[self.course.pk])
        self.assertRedirects(self.client.get(url), f"{reverse('login')}?next={url}")

        self.student.set_password("test-password")
        self.student.save()
        response = self.client.post(reverse("login"), {
            "username": self.student.username,
            "password": "test-password",
            "next": url,
        })
        self.assertRedirects(response, url)

    def test_enrolment_from_course_keeps_its_course_and_prevents_duplicate(self):
        self.client.force_login(self.student)
        url = reverse("course_enrolment", args=[self.course.pk])
        response = self.client.post(url, {"course": self.other_course.pk})
        self.assertRedirects(response, reverse("my_courses"))
        enrolment = Enrolment.objects.get()
        self.assertEqual(enrolment.course, self.course)
        self.assertEqual(enrolment.student, self.student)

        response = self.client.post(url)
        self.assertFormError(response.context["form"], "course", "Ви вже записані на цей курс.")
        self.assertEqual(Enrolment.objects.count(), 1)

    def test_catalogue_form_rejects_closed_course(self):
        self.client.force_login(self.student)
        response = self.client.post(reverse("enroll_course"), {"course": self.closed_course.pk})
        self.assertEqual(response.status_code, 200)
        self.assertIn("course", response.context["form"].errors)
        self.assertFalse(Enrolment.objects.exists())

    def test_my_courses_only_lists_current_students_active_enrolments(self):
        own = Enrolment.objects.create(student=self.student, course=self.course)
        Enrolment.objects.create(student=self.student, course=self.other_course, is_active=False)
        Enrolment.objects.create(student=self.other_student, course=self.closed_course)

        url = reverse("my_courses")
        self.assertRedirects(self.client.get(url), f"{reverse('login')}?next={url}")
        self.client.force_login(self.student)
        response = self.client.get(url)
        self.assertQuerySetEqual(response.context["enrolments"], [own])

    def test_lesson_creation_requires_permission_and_uses_course_from_url(self):
        url = reverse("lesson_create", args=[self.course.pk])
        details = reverse("course_details", args=[self.course.pk])
        self.assertRedirects(self.client.get(url), f"{reverse('login')}?next={url}")
        self.client.force_login(self.student)
        self.assertNotContains(self.client.get(details), url)
        self.assertEqual(self.client.post(url, {"title": "ORM"}).status_code, 403)
        self.assertFalse(Lesson.objects.exists())

        permission = Permission.objects.get(content_type__app_label="courses", codename="add_lesson")
        self.student.user_permissions.add(permission)
        self.assertContains(self.client.get(details), url)

        response = self.client.post(url, {"title": ""})
        self.assertIn("title", response.context["form"].errors)
        self.assertFalse(Lesson.objects.exists())

        response = self.client.post(url, {
            "title": "Django ORM",
            "description": "Робота з QuerySet.",
            "course": self.other_course.pk,
        })
        lesson = Lesson.objects.get(course=self.course)
        lesson_url = reverse("lesson_detail", args=[lesson.pk])
        self.assertRedirects(response, lesson_url)
        self.assertContains(self.client.get(details), lesson_url)
        self.assertContains(self.client.get(lesson_url), "Робота з QuerySet.")
