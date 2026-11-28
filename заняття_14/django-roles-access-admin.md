# Ролі, доступ до записів і Django Admin

## Приклад задачі

В `edu_platform` студент записується на курс, а викладач керує своїми курсами. Викладач Олена може редагувати курс «Python для початківців», який їй призначено. Інший викладач може працювати зі своїм курсом «Основи SQL». Щоб таке правило працювало, Django має перевірити вхід, роль і доступ до конкретного курсу.

Приклади спираються на наявний код `edu_platform`. У плані заняття навчальний блок названо `Module`, а запис на курс — `Enrollment`. У стартовому коді ці моделі називаються `Lesson` і `Enrolment`. Назва курсу зберігається в полі `title`.

## 1. Хто увійшов і що йому дозволено

| Перевірка | Запитання | Приклад у Django |
| --- | --- | --- |
| Аутентифікація | Хто робить запит? | Після входу Django відновлює користувача із сесії. У view він доступний як `request.user`. |
| Авторизація за роллю | Чи дозволена цій ролі така дія? | Сторінку керування курсами відкриває користувач із роллю `teacher`. |
| Авторизація на рівні об'єкта | Чи дозволена дія з цим записом? | Редагувати курс може викладач, призначений саме цьому курсу. |

`@login_required` перевіряє, чи користувач увійшов. Гість отримує перенаправлення на `LOGIN_URL`. Параметр `next` передає адресу, на яку можна повернути користувача після входу. Студент і викладач однаково проходять цю перевірку, тому наступним кроком перевіряємо роль.

## 2. Де зберігається роль

Додайте до `courses/models/profile.py` модель профілю та імпортуйте її в `courses/models/__init__.py` через `from .profile import Profile`.

```python
from django.conf import settings
from django.db import models


class Profile(models.Model):
    STUDENT = "student"
    TEACHER = "teacher"
    ROLE_CHOICES = [(STUDENT, "Студент"), (TEACHER, "Викладач")]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)

    def __str__(self):
        return f"{self.user} ({self.get_role_display()})"
```

- `settings.AUTH_USER_MODEL` посилається на модель користувача, вибрану в налаштуваннях проєкту.
- `OneToOneField` дозволяє мати щонайбільше один профіль на користувача. Завдяки `related_name="profile"` доступ до нього має вигляд `user.profile`. Після створення облікового запису профіль треба додати окремо, наприклад через admin.
- `choices` задає варіанти для форми та її валідації. У базі зберігається `teacher`, а в Django Admin відображається підпис «Викладач».
- `on_delete=models.CASCADE` видаляє профіль разом із користувачем.

## 3. Пов'язуємо дані з користувачами

| Зв'язок | Що він дозволяє визначити |
| --- | --- |
| `Profile.user` | Роль користувача в проєкті. |
| `Course.teacher` | Хто відповідає за курс. Один викладач може вести кілька курсів. |
| `Lesson.course` | До якого курсу належить заняття. Через `course.lessons.all()` можна отримати його заняття. |
| `Enrolment.student` і `Enrolment.course` | Який студент записався на який курс. Через `course.enrolments.all()` можна отримати записи на курс. |

У `courses/models/course.py` імпортуйте `settings` через `from django.conf import settings` та додайте поле до класу `Course`.

```python
teacher = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.SET_NULL,
    related_name="teaching_courses",
    null=True,
    blank=True,
)
```

`null=True` дозволяє зберігати порожнє значення в базі, а `blank=True` дозволяє залишити поле порожнім у формі. Так наявні курси можна перенести через міграцію й призначити викладачів пізніше. З `SET_NULL` курс залишиться в базі після видалення облікового запису викладача. Зв'язок `Lesson.course` уже є у стартовому коді. У ньому `CASCADE` означає, що видалення курсу видалить пов'язані заняття. Це також стосується `Enrolment.course`.

```bash
python manage.py makemigrations
python manage.py migrate
```

Якщо для занять потрібен ручний порядок, можна додати поле `order = models.PositiveIntegerField(default=1)` і явно впорядковувати записи через `order_by("order", "pk")`. Значення `pk` визначає порядок, коли кілька занять мають однаковий номер.

## 4. Перевіряємо роль і показуємо свої курси

У `courses/permissions.py` опишіть перевірку ролі. `hasattr(user, "profile")` обробляє випадок, коли користувач увійшов, але профіль ще не створено.

```python
from .models import Profile


def is_teacher(user):
    return (
        user.is_authenticated
        and hasattr(user, "profile")
        and user.profile.role == Profile.TEACHER
    )
```

Для студентської сторінки за потреби можна зробити таку саму перевірку з `Profile.STUDENT`. У `courses/views.py` додайте потрібні імпорти та функцію для кабінету викладача.

```python
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import get_object_or_404, redirect, render

from .models import Course
from .permissions import is_teacher


@login_required
@user_passes_test(is_teacher)
def teacher_dashboard(request):
    courses = Course.objects.filter(teacher=request.user).order_by("title", "pk")
    return render(request, "teacher_dashboard.html", {"courses": courses})
```

`user_passes_test` викликає `is_teacher(request.user)`. У цьому прикладі гість і користувач, який не пройшов перевірку ролі, отримують перенаправлення на вхід. Якщо потрібна відповідь `403 Forbidden` для користувача з невідповідною роллю, можна перевірити роль у view і викликати `raise PermissionDenied` з `django.core.exceptions`.

`filter(teacher=request.user)` обмежує вибірку ще до передавання в шаблон. Порожній список означає, що викладачеві поки не призначено курсів. Якщо в шаблоні для кожного курсу потрібні пов'язані заняття і записи студентів, `.prefetch_related("lessons", "enrolments")` може завантажити їх наперед. Правило доступу задає саме `filter()`.

Створіть `courses/templates/teacher_dashboard.html`.

```django
{% extends "base.html" %}

{% block content %}
    <h1>Мої курси викладача</h1>
    <p><a href="{% url 'course_create' %}">Створити курс</a></p>
    <ul>
    {% for course in courses %}
        <li>
            {{ course.title }}
            <a href="{% url 'course_update' course.pk %}">Редагувати</a>
            <a href="{% url 'course_delete' course.pk %}">Видалити</a>
        </li>
    {% empty %}
        <li>Вам ще не призначено курсів.</li>
    {% endfor %}
    </ul>
{% endblock %}
```

Якщо у вас уже є сторінка «Мої записи», перевірте її після змін. Для вибірки можна використати `Enrolment.objects.filter(student=request.user, is_active=True)`. Тут `is_active=True` залишає лише активні записи на курси.

## 5. Створюємо, редагуємо й видаляємо курс

У `courses/forms.py` опишіть поля, доступні для зміни. Власника курсу визначає сервер через `request.user`.

```python
from django import forms

from .models import Course


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ["title", "description", "lessons_number", "start_date"]
```

Додайте у `courses/views.py` імпорт `from .forms import CourseForm` і наведені функції.

```python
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

    return render(request, "teacher_course_form.html", {"form": form})


@login_required
@user_passes_test(is_teacher)
def course_update(request, pk):
    course = get_object_or_404(Course, pk=pk, teacher=request.user)

    if request.method == "POST":
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            return redirect("teacher_dashboard")
    else:
        form = CourseForm(instance=course)

    return render(request, "teacher_course_form.html", {"form": form})


@login_required
@user_passes_test(is_teacher)
def course_delete(request, pk):
    course = get_object_or_404(Course, pk=pk, teacher=request.user)

    if request.method == "POST":
        course.delete()
        return redirect("teacher_dashboard")

    return render(request, "teacher_course_confirm_delete.html", {"course": course})
```

| Дія | Як Django її обробляє |
| --- | --- |
| Створення | `save(commit=False)` готує новий об'єкт. View встановлює `teacher` і зберігає об'єкт через `course.save()`. |
| Редагування | `instance=course` заповнює форму наявними даними під час `GET` і спрямовує `save()` на цей самий запис під час `POST`. |
| Видалення | `GET` показує підтвердження. `POST` із CSRF-токеном виконує видалення. |
| Чужий або відсутній курс | `get_object_or_404()` шукає за двома умовами одночасно. ID має збігатися і курс має бути призначено поточному викладачу. Якщо збігу немає, Django повертає `404`. |

Пошук курсу відбувається перед обробкою форми, тому правило діє для обох запитів. Посилання в шаблоні допомагає користувачу перейти на сторінку, а доступ до неї контролює view. У разі помилок форма зберігає введені значення. Після успішного збереження чи видалення браузер переходить до списку через `redirect()`.

Додайте до `urlpatterns` у `courses/urls.py` чотири маршрути. Розмістіть їх до завершальної дужки списку.

```python
path("teacher/courses/", views.teacher_dashboard, name="teacher_dashboard"),
path("teacher/courses/new/", views.course_create, name="course_create"),
path("teacher/courses/<int:pk>/edit/", views.course_update, name="course_update"),
path("teacher/courses/<int:pk>/delete/", views.course_delete, name="course_delete"),
```

Створіть `courses/templates/teacher_course_form.html`.

```django
{% extends "base.html" %}

{% block content %}
    <h1>Дані курсу</h1>
    <form method="post">
        {% csrf_token %}
        {{ form.as_p }}
        <button type="submit">Зберегти</button>
    </form>
{% endblock %}
```

Створіть `courses/templates/teacher_course_confirm_delete.html`.

```django
{% extends "base.html" %}

{% block content %}
    <h1>Видалити курс «{{ course.title }}»?</h1>
    <p>Пов'язані заняття й записи студентів також буде видалено.</p>
    <form method="post">
        {% csrf_token %}
        <button type="submit">Підтвердити видалення</button>
    </form>
    <a href="{% url 'teacher_dashboard' %}">Скасувати</a>
{% endblock %}
```

Те саме правило можна застосувати до занять. Під час створення спочатку знайдіть доступний курс через `get_object_or_404(Course, pk=course_id, teacher=request.user)`, а потім призначте його новому заняттю на сервері. Для зміни чи видалення заняття використайте `get_object_or_404(Lesson, pk=lesson_id, course__teacher=request.user)`. Подвійне підкреслення в `course__teacher` дає ORM змогу перевірити викладача через зв'язок заняття з курсом.

## 6. Налаштовуємо Django Admin

`ModelAdmin` визначає, як конкретна модель виглядає в адмінці. У `courses/admin.py` замініть наявні реєстрації `Course`, `Lesson` і `Enrolment` відповідними класами. Для кожної моделі має бути одна реєстрація.

```python
from django.contrib import admin

from .models import Course, Enrolment, Lesson, Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role")
    list_filter = ("role",)
    search_fields = ("user__username", "user__email")


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "teacher", "is_active", "start_date")
    list_filter = ("is_active", "teacher")
    search_fields = ("title", "teacher__username")
    ordering = ("-start_date", "pk")


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("title", "course")
    list_filter = ("course",)
    search_fields = ("title", "course__title")


@admin.register(Enrolment)
class EnrolmentAdmin(admin.ModelAdmin):
    list_display = ("student", "course", "is_active", "created_at")
    list_filter = ("is_active", "course")
    search_fields = ("student__username", "course__title")
```

| Налаштування | Що змінює |
| --- | --- |
| `list_display` | Колонки списку. Викладача та стан курсу видно відразу. |
| `list_filter` | Бічні фільтри. Можна залишити тільки активні курси або курси вибраного викладача. |
| `search_fields` | Поля текстового пошуку. `teacher__username` шукатиме за іменем пов'язаного користувача. |
| `ordering` | Початковий порядок. Мінус у `"-start_date"` означає, що пізніші дати йдуть першими. |

Роль `teacher` керує доступом на сторінках нашого сайту. Для входу в стандартний Django Admin обліковий запис має бути активним і мати `is_staff=True`. Доступні в адмінці дії залежать від дозволів на модель. Django створює дозволи `view`, `add`, `change` та `delete` під час міграцій. Їх можна призначати користувачеві або групі. Наприклад, активний staff-користувач у групі з єдиним дозволом `view_course` може переглядати курси. Правила `teacher=request.user` з наших view діють на сторінках сайту. Щоб аналогічно обмежити записи в адмінці, там потрібно окремо налаштувати доступ.

У практиці з `lost_and_found` група «Оператори бюро» використовується як роль для сторінок сайту, а поле `assigned_to` визначає доступ до запису. У другій вправі група «Помічники бюро» отримує дозвіл `view_item` для перегляду в Django Admin. Група може слугувати і ознакою ролі, і способом видати дозволи групі користувачів.

## Питання для самоперевірки

1. Яку перевірку додає `@user_passes_test(is_teacher)` після `@login_required`?
2. Чому потрібна перевірка `hasattr(user, "profile")`?
3. Чому у `CourseForm` відсутнє поле `teacher` і де воно заповнюється?
4. Як можуть відрізнятися відповіді для студента без потрібної ролі та для викладача, який відкрив чужий курс?
5. Чому `CourseForm(request.POST, instance=course)` оновлює наявний курс?
6. Для чого потрібні `is_staff` і `view_course`, якщо користувач уже має роль `teacher`?

## Документація

- [Аутентифікація, групи, дозволи та декоратори Django](https://docs.djangoproject.com/en/6.0/topics/auth/default/)
- [Налаштування Django Admin](https://docs.djangoproject.com/en/6.0/ref/contrib/admin/)
