from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required, user_passes_test
from django.db import IntegrityError, transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.html import format_html
from django.views.generic import TemplateView

from .forms import EnrolmentForm, LessonForm, TeacherQuestionForm, CourseForm
from .models import Course, Enrolment, Lesson
from .functions import is_teacher, is_student

class AboutView(TemplateView):
    template_name = "about.html"


def index(request):
    courses = Course.objects.filter(is_active=True).order_by("start_date", "pk")[:6]
    return render(request, "index.html", {"courses": courses})


@login_required
def profile(request):
    return render(request, "profile.html")


def courses_list(request):
    courses = Course.objects.order_by("-is_active", "start_date", "pk")
    return render(request, "course_list.html", {"courses": courses})


def course_details(request, pk):
    course = get_object_or_404(Course, pk=pk)
    is_enrolled = request.user.is_authenticated and course.enrolments.filter(
        student=request.user,
        is_active=True,
    ).exists()

    return render(request, "course_details.html", {
        "course": course,
        "lessons": course.lessons.order_by("pk"),
        "is_enrolled": is_enrolled,
    })


def contacts(request):
    return render(request, "contacts.html")


def lesson_detail(request, lesson_id):
    lesson = get_object_or_404(Lesson.objects.select_related("course"), pk=lesson_id)
    return render(request, "lesson_detail.html", {"lesson": lesson})


@login_required
@permission_required("courses.add_lesson", raise_exception=True)
def lesson_create(request, pk):
    course = get_object_or_404(Course, pk=pk)
    form = LessonForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        lesson = form.save(commit=False)
        lesson.course = course
        lesson.save()
        messages.success(request, "Урок додано до курсу.")
        return redirect("lesson_detail", lesson_id=lesson.pk)

    return render(request, "lesson_form.html", {"course": course, "form": form})


def course_100(request):
    number = request.GET.get("n", "0")
    return HttpResponse(format_html(
        "Hello Django!<br/>Course is 100!<br/>Method: {}<br/>GET param: {}",
        request.method,
        number,
    ))


def old_contacts(request):
    return redirect("contacts")


def ask_teacher(request):
    form = TeacherQuestionForm(request.POST if request.method == "POST" else None)
    if form.is_valid():
        return render(request, "question_sent.html", {"data": form.cleaned_data})

    return render(request, "ask_teacher.html", {"form": form})


@login_required
def enroll_course(request, pk=None):
    if pk is not None:
        course = get_object_or_404(Course, pk=pk, is_active=True)
    else:
        course = None

    form = EnrolmentForm(
        request.POST if request.method == "POST" else None,
        course=course,
    )
    if form.is_valid():
        enrolment = form.save(commit=False)
        enrolment.student = request.user
        active_enrolments = Enrolment.objects.filter(
            course=enrolment.course,
            student=request.user,
            is_active=True,
        )

        if active_enrolments.exists():
            form.add_error("course", "Ви вже записані на цей курс.")
        else:
            try:
                with transaction.atomic():
                    enrolment.save()
            except IntegrityError:
                if not active_enrolments.exists():
                    raise
                form.add_error("course", "Ви вже записані на цей курс.")
            else:
                messages.success(request, "Ви записалися на курс.")
                return redirect("my_courses")

    return render(request, "enroll_course.html", {"form": form, "course": course})


@login_required
def my_courses(request):
    enrolments = (
        Enrolment.objects.filter(student=request.user, is_active=True)
        .select_related("course")
        .order_by("-created_at", "-pk")
    )
    return render(request, "my_courses.html", {"enrolments": enrolments})


@login_required
@user_passes_test(is_teacher)
def teacher_dashboard(request):
    courses = Course.objects.filter(teacher=request.user)

    return render(request, "teacher_dashboard.html", {"courses": courses})


@login_required
@user_passes_test(is_teacher)
def course_create(request):
    if request.method == "POST":
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save(commit=False)
            course.teacher = request.user
            course.save()
            return redirect("teacher_dashboard")
    else:
        form = CourseForm()

    return render(request, "create_course.html", {"form": form})