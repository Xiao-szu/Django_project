from django.conf import settings
from django.db import models


class BlogPost(models.Model):
    """One short blog post, owned by a registered user."""

    title = models.CharField(max_length=200)
    text = models.TextField()
    date_added = models.DateTimeField(auto_now_add=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="blog_posts",
    )

    class Meta:
        # The home page asks for chronological order; keep it as the default too.
        ordering = ["date_added", "id"]
        verbose_name = "blog post"
        verbose_name_plural = "blog posts"

    def __str__(self):
        return self.title
