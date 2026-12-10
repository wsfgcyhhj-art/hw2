from django.urls import path

from . import views

urlpatterns = [
    path("register/", views.register, name="user-register"),
    path("login/", views.LoginView.as_view(), name="user-login"),
    path("confirm/", views.confirm, name="user-confirm"),
]
