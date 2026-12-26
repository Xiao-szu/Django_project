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


@login_required
def new_post(request):
    """Registered users add a post; the owner is set on the server."""
    if request.method == "POST":
        form = BlogPostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.owner = request.user
            post.save()
            messages.success(request, "Post added.")
            return redirect("blogs:home")
    else:
        form = BlogPostForm()
    return render(request, "blogs/post_form.html", {"form": form, "heading": "New post"})


@login_required
def edit_post(request, post_id):
    """Edit a post, but only its owner may do so.

    Ownership is checked *before* the form is bound or validated, so another
    user cannot even trigger validation of a post that is not theirs.
    """
    post = get_object_or_404(BlogPost, pk=post_id)
    if post.owner_id != request.user.id:
        return render(request, "blogs/forbidden.html", {"post": post}, status=403)

    if request.method == "POST":
        form = BlogPostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            messages.success(request, "Post updated.")
            return redirect("blogs:home")
    else:
        form = BlogPostForm(instance=post)
    return render(
        request,
        "blogs/post_form.html",
        {"form": form, "heading": "Edit post", "post": post},
    )


login_view = LoginView.as_view(template_name="blogs/login.html")
logout_view = LogoutView.as_view()
