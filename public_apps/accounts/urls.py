from django.urls import path, include
from .views import after_login
from .views import tenant_dashboard, register, CustomSignupView

urlpatterns = [
    path("after-login/", after_login, name="after-login"),
    path("accounts/", include("allauth.urls")),  # login, logout, social logins
    path("dashboard/", tenant_dashboard, name="tenant_dashboard"),
    path("accounts/register/", register, name="register"),
    path("signup/", CustomSignupView.as_view(), name="account_signup"),
]