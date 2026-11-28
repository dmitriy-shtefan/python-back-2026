from django.conf import settings
from django.db import models


class BoardGame(models.Model):
    title = models.CharField(max_length=100)
    max_players = models.PositiveSmallIntegerField()
    is_available = models.BooleanField()

    def __str__(self):
        return self.title


class GameReservation(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Очікує підтвердження"
        CONFIRMED = "confirmed", "Підтверджено"
        CANCELLED = "cancelled", "Скасовано"

    game = models.ForeignKey(
        BoardGame, on_delete=models.PROTECT, related_name="reservations"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="game_reservations",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=12, choices=Status.choices, default=Status.PENDING
    )

    class Meta:
        ordering = ("-created_at", "-pk")
        constraints = [
            models.UniqueConstraint(
                fields=("game",),
                condition=models.Q(status__in=("pending", "confirmed")),
                name="one_active_reservation_per_game",
            ),
        ]

    def __str__(self):
        return f"{self.game} ({self.user})"


def games_with_availability():
    active_reservations = GameReservation.objects.filter(
        game=models.OuterRef("pk"),
        status__in=(GameReservation.Status.PENDING, GameReservation.Status.CONFIRMED),
    )
    return BoardGame.objects.annotate(is_reserved=models.Exists(active_reservations)).order_by(
        "title", "pk"
    )
