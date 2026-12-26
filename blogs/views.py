from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import get_object_or_404, redirect, render

from .forms import  RegisterForm
from .models import BlogPost


def home(request):
    """Public home page: every post, oldest first (chronological order)."""
    posts = BlogPost.objects.select_related("owner").order_by("date_added", "id")
    return render(request, "blogs/home.html", {"posts": posts})


def register(request):
    """Self-service registration; logs the new user in right away."""
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            messages.success(request, "Welcome! Your account has been created.")
            return redirect("blogs:home")
    else:
        form = RegisterForm()
    return render(request, "blogs/register.html", {"form": form})


login_view = LoginView.as_view(template_name="blogs/login.html")
logout_view = LogoutView.as_view()
