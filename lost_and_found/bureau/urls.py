from django.contrib.auth import views as auth_views
from django.urls import path

from . import views


urlpatterns = [
    path("", views.home, name="home"),
    path("found/", views.found, name="found"),
    path("pickup/", views.pickup, name="pickup"),
    path("lost/report/", views.report_lost, name="report_lost"),
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("operator/items/", views.operator_items, name="operator_items"),
    path(
        "operator/items/<int:pk>/edit/",
        views.edit_operator_item,
        name="edit_operator_item",
    ),
]
