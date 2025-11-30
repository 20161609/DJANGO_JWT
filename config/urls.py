from django.contrib import admin
from django.urls import path
from accounts import views as account_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", account_views.index, name="index"),
    path("test/", account_views.test_root, name="test_root"),
    path("auth/signup/", account_views.signup, name="signup"),
    path("auth/signin/", account_views.signin, name="signin"),
    path("auth/signout/", account_views.signout, name="signout"),
    path("auth/me/", account_views.me, name="me"),
]
