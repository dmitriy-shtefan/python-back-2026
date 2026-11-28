from django.contrib import admin

from .models import BoardGame, GameReservation


@admin.register(BoardGame)
class BoardGameAdmin(admin.ModelAdmin):
    list_display = ("title", "max_players", "is_available")
    list_filter = ("is_available",)
    search_fields = ("title",)


@admin.register(GameReservation)
class GameReservationAdmin(admin.ModelAdmin):
    list_display = ("game", "user", "status", "created_at")
    list_filter = ("status",)
    list_select_related = ("game", "user")
    search_fields = ("game__title", "user__username")
