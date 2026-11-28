from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    path("", views.game_list, name="game_list"),
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("reservations/new/", views.reserve_game, name="reserve_game"),
    path("reservations/mine/", views.my_reservations, name="my_reservations"),
    path(
        "reservations/<int:pk>/cancel/",
        views.cancel_reservation,
        name="cancel_reservation",
    ),
    path("club/queue/", views.reservation_queue, name="reservation_queue"),
    path(
        "club/queue/<int:pk>/confirm/",
        views.confirm_reservation,
        name="confirm_reservation",
    ),
]
