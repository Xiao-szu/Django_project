from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BlogPostForm, RegisterForm
from .models import BlogPost


def home(request):
    """Public home page: every post, oldest first (chronological order)."""
    posts = BlogPost.objects.select_related("owner").order_by("date_added", "id")
    return render(request, "blogs/home.html", {"posts": posts})


