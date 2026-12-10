from django.urls import path

from . import views

urlpatterns = [
    path("register/", views.RegistrationView.as_view(), name="user-register"),
    path("login/", views.LoginView.as_view(), name="user-login"),
    path("confirm/", views.ConfirmationView.as_view(), name="user-confirm"),
]
