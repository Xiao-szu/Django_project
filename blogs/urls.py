from django.urls import path

from . import views

app_name = "blogs"

urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("new/", views.new_post, name="new_post"),
    path("edit/<int:post_id>/", views.edit_post, name="edit_post"),
]

