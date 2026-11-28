from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import LostItemForm
from .models import Item

OPERATOR_GROUP = "Оператори бюро"


def home(request):
    return render(request, "bureau/home.html")


def found(request):
    items = [
        {
            "name": "Синя парасолька",
            "place": "Гардероб",
            "date": "09.11.2026",
        },
        {
            "name": "Чорні навушники",
            "place": "Кабінет 204",
            "date": "06.11.2026",
        },
        {
            "name": "Зелена пляшка для води",
            "place": "Спортивна зала",
            "date": "05.11.2026",
        },
    ]
    return render(request, "bureau/found.html", {"items": items})


def pickup(request):
    return render(request, "bureau/pickup.html")


def report_lost(request):
    form = LostItemForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Повідомлення про загублену річ збережено.")
        return redirect("report_lost")

    return render(request, "bureau/report_lost.html", {"form": form})


def get_operator_items(user):
    # Перевірте роль і поверніть тільки записи цього оператора.
    return Item.objects.none()


@login_required
def operator_items(request):
    items = get_operator_items(request.user).order_by("-date", "-pk")
    return render(request, "bureau/operator_items.html", {"items": items})


@login_required
@require_http_methods(["GET", "POST"])
def edit_operator_item(request, pk):
    item = get_object_or_404(get_operator_items(request.user), pk=pk)
    form = LostItemForm(
        request.POST if request.method == "POST" else None,
        instance=item,
    )
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Повідомлення оновлено.")
        return redirect("operator_items")

    return render(request, "bureau/edit_operator_item.html", {"form": form})
