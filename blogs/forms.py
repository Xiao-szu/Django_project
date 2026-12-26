from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import BlogPost

class RegisterForm(UserCreationForm):
    """Username + two passwords; the default UserCreationForm is fine."""

    class Meta(UserCreationForm.Meta):
        fields = ["username"]
        labels = {"username": "Username"}

class BlogPostForm(forms.ModelForm):
    """Title and text only.

    The owner is deliberately NOT a form field: the view assigns
    ``request.user`` so a visitor cannot post as somebody else.
    """

    class Meta:
        model = BlogPost
        fields = ["title", "text"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Post title"}),
            "text": forms.Textarea(attrs={"rows": 6, "placeholder": "Write your post..."}),
        }