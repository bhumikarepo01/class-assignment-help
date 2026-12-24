from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .forms import EmailAuthenticationForm

app_name = "customers"
urlpatterns = [
    path("", views.account_home, name="index"),
    path(
        "login/",
        auth_views.LoginView.as_view(
            template_name="customers/login.html",
            authentication_form=EmailAuthenticationForm,
        ),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("register/", views.register, name="register"),
]
