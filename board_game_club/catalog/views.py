from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import GameReservationForm
from .models import GameReservation, games_with_availability

CLUB_STAFF_GROUP = "Працівники клубу"


def is_club_staff(user):
    return user.groups.filter(name=CLUB_STAFF_GROUP).exists()


def game_list(request):
    query = request.GET.get("q", "").strip()
    games = games_with_availability().filter(title__icontains=query)
    return render(request, "catalog/game_list.html", {
        "games": games,
        "query": query,
        "show_queue": request.user.is_authenticated and is_club_staff(request.user),
    })


@login_required
def reserve_game(request):
    if request.method == "POST":
        form = GameReservationForm(request.POST)
        if form.is_valid():
            reservation = form.save(commit=False)
            reservation.user = request.user
            try:
                with transaction.atomic():
                    reservation.save()
            except IntegrityError:
                if games_with_availability().filter(
                    pk=reservation.game_id, is_reserved=True
                ).exists():
                    form.add_error("game", "Цю гру вже забронювали. Виберіть іншу.")
                else:
                    raise
            else:
                messages.success(request, "Заявку надіслано.")
                return redirect("catalog:my_reservations")
    else:
        form = GameReservationForm(initial={"game": request.GET.get("game")})

    return render(request, "catalog/reservation_form.html", {"form": form})


@login_required
def my_reservations(request):
    reservations = GameReservation.objects.filter(user=request.user).select_related("game")
    return render(request, "catalog/my_reservations.html", {"reservations": reservations})


@login_required
@require_POST
def cancel_reservation(request, pk):
    reservations = GameReservation.objects.filter(user=request.user)
    reservation = get_object_or_404(reservations, pk=pk)
    cancelled = reservations.filter(
        pk=reservation.pk,
        status__in=(GameReservation.Status.PENDING, GameReservation.Status.CONFIRMED),
    ).update(status=GameReservation.Status.CANCELLED)
    if cancelled:
        messages.success(request, "Бронювання скасовано.")
    return redirect("catalog:my_reservations")


@login_required
def reservation_queue(request):
    if not is_club_staff(request.user):
        raise PermissionDenied

    reservations = GameReservation.objects.filter(
        status=GameReservation.Status.PENDING,
    ).select_related("game", "user").order_by("created_at", "pk")
    return render(request, "catalog/reservation_queue.html", {"reservations": reservations})


@login_required
@require_POST
def confirm_reservation(request, pk):
    # Додайте перевірку ролі перед підтвердженням заявки.
    reservation = get_object_or_404(GameReservation, pk=pk)
    confirmed = GameReservation.objects.filter(
        pk=reservation.pk,
        status=GameReservation.Status.PENDING,
    ).update(status=GameReservation.Status.CONFIRMED)
    if confirmed:
        messages.success(request, "Бронювання підтверджено.")
    return redirect("catalog:reservation_queue")
