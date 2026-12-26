from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import BlogPost

class RegisterForm(UserCreationForm):
    """Username + two passwords; the default UserCreationForm is fine."""

    class Meta(UserCreationForm.Meta):
        fields = ["username"]
        labels = {"username": "Username"}
