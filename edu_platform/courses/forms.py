from django import forms
from .models import Course, Enrolment, Lesson


class TeacherQuestionForm(forms.Form):
    name = forms.CharField(max_length=100, label="Імʼя")
    email = forms.EmailField(label="Email")
    question = forms.CharField(
        label="Питання",
        min_length=10,
        widget=forms.Textarea
    )

    def clean_question(self):
        question = self.cleaned_data['question']
        if "???" in question:
            raise forms.ValidationError("Сформулюйте питання без повтору ???.")

        return question


class EnrolmentForm(forms.ModelForm):
    class Meta:
        model = Enrolment
        fields = ['course']

        labels = {
            'course': 'Курс'
        }

    def __init__(self, *args, course=None, **kwargs):
        super().__init__(*args, **kwargs)
        courses = Course.objects.filter(is_active=True).order_by("title", "pk")
        if course is not None:
            courses = courses.filter(pk=course.pk)
            self.initial["course"] = course.pk
            self.fields["course"].disabled = True
            self.fields["course"].widget = forms.HiddenInput()
        self.fields["course"].queryset = courses


class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ["title", "description"]
        labels = {"title": "Назва уроку", "description": "Матеріали уроку"}
        widgets = {"description": forms.Textarea(attrs={"rows": 8})}


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = [
            "title",
            "description",
            "is_active",
            "lessons_number",
            "start_date"
        ]
        labels = {
            "title": "Назва Курсу",
            "description": "Опис Курсу",
            "is_active": "Активний?",
            "lessons_number": "Кількість Уроків",
            "start_date": "Дата Початку"
        }
