from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .forms import BlogPostForm
from .models import BlogPost

User = get_user_model()


class BlogPostModelTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user("alice", password="alicepw12345")

    def test_str_returns_title(self):
        post = BlogPost.objects.create(title="Hello", text="World", owner=self.alice)
        self.assertEqual(str(post), "Hello")

    def test_post_is_linked_to_its_owner(self):
        post = BlogPost.objects.create(title="T", text="X", owner=self.alice)
        self.assertEqual(post.owner, self.alice)
        self.assertIn(post, self.alice.blog_posts.all())

    def test_default_ordering_is_older_first(self):
        first = BlogPost.objects.create(title="First", text="1", owner=self.alice)
        second = BlogPost.objects.create(title="Second", text="2", owner=self.alice)
        now = timezone.now()
        BlogPost.objects.filter(pk=first.pk).update(date_added=now - timedelta(days=2))
        BlogPost.objects.filter(pk=second.pk).update(date_added=now - timedelta(days=1))
        self.assertEqual(list(BlogPost.objects.all()), [first, second])

    def test_form_only_exposes_title_and_text(self):
        # owner must not be editable through the post form
        self.assertEqual(list(BlogPostForm().fields), ["title", "text"])


class HomePageTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user("alice", password="alicepw12345")
        self.older = BlogPost.objects.create(title="Older post", text="Old text", owner=self.alice)
        self.newer = BlogPost.objects.create(title="Newer post", text="New text", owner=self.alice)
        now = timezone.now()
        BlogPost.objects.filter(pk=self.older.pk).update(date_added=now - timedelta(days=1))
        BlogPost.objects.filter(pk=self.newer.pk).update(date_added=now)

    def test_home_is_public(self):
        response = self.client.get(reverse("blogs:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Older post")
        self.assertContains(response, "Newer post")

    def test_home_lists_posts_oldest_first(self):
        body = self.client.get(reverse("blogs:home")).content.decode()
        self.assertLess(body.index("Older post"), body.index("Newer post"))

    def test_anonymous_sees_no_edit_link(self):
        response = self.client.get(reverse("blogs:home"))
        self.assertNotContains(response, reverse("blogs:edit_post", args=[self.older.pk]))


class AuthAndPostingTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user("alice", password="alicepw12345")
        self.bob = User.objects.create_user("bob", password="bobpw12345")

    def test_new_post_requires_login(self):
        response = self.client.get(reverse("blogs:new_post"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("blogs:login"), response.url)

    def test_edit_post_requires_login(self):
        post = BlogPost.objects.create(title="T", text="X", owner=self.alice)
        response = self.client.get(reverse("blogs:edit_post", args=[post.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("blogs:login"), response.url)

    def test_logged_in_user_can_create_post(self):
        self.client.force_login(self.alice)
        response = self.client.post(
            reverse("blogs:new_post"), {"title": "My post", "text": "Hello"}
        )
        self.assertRedirects(response, reverse("blogs:home"))
        post = BlogPost.objects.get(title="My post")
        self.assertEqual(post.owner, self.alice)

    def test_owner_field_injected_in_post_is_ignored(self):
        self.client.force_login(self.alice)
        self.client.post(
            reverse("blogs:new_post"),
            {"title": "Spoof", "text": "x", "owner": self.bob.pk},
        )
        post = BlogPost.objects.get(title="Spoof")
        self.assertEqual(post.owner, self.alice)

    def test_invalid_post_is_not_saved(self):
        self.client.force_login(self.alice)
        response = self.client.post(
            reverse("blogs:new_post"), {"title": "", "text": ""}
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(BlogPost.objects.count(), 0)

    def test_owner_can_edit_own_post(self):
        post = BlogPost.objects.create(title="Old", text="Old text", owner=self.alice)
        self.client.force_login(self.alice)
        response = self.client.post(
            reverse("blogs:edit_post", args=[post.pk]),
            {"title": "New", "text": "New text"},
        )
        self.assertRedirects(response, reverse("blogs:home"))
        post.refresh_from_db()
        self.assertEqual(post.title, "New")
        self.assertEqual(post.text, "New text")
        self.assertEqual(BlogPost.objects.count(), 1)

    def test_owner_sees_prefilled_edit_form(self):
        post = BlogPost.objects.create(title="Old title", text="Old text", owner=self.alice)
        self.client.force_login(self.alice)
        response = self.client.get(reverse("blogs:edit_post", args=[post.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Old title")

    def test_other_user_cannot_edit_post(self):
        post = BlogPost.objects.create(title="Old", text="Old text", owner=self.alice)
        self.client.force_login(self.bob)
        response = self.client.get(reverse("blogs:edit_post", args=[post.pk]))
        self.assertEqual(response.status_code, 403)
        response = self.client.post(
            reverse("blogs:edit_post", args=[post.pk]),
            {"title": "Hacked", "text": "Hacked"},
        )
        self.assertEqual(response.status_code, 403)
        post.refresh_from_db()
        self.assertEqual(post.title, "Old")
        self.assertEqual(post.text, "Old text")

    def test_edit_missing_post_is_404(self):
        self.client.force_login(self.alice)
        response = self.client.get(reverse("blogs:edit_post", args=[9999]))
        self.assertEqual(response.status_code, 404)

    def test_home_edit_link_only_for_owner(self):
        post = BlogPost.objects.create(title="Alice only", text="x", owner=self.alice)
        self.client.force_login(self.alice)
        self.assertContains(
            self.client.get(reverse("blogs:home")),
            reverse("blogs:edit_post", args=[post.pk]),
        )
        self.client.force_login(self.bob)
        self.assertNotContains(
            self.client.get(reverse("blogs:home")),
            reverse("blogs:edit_post", args=[post.pk]),
        )


class AuthFlowTests(TestCase):
    def test_register_creates_and_logs_in_user(self):
        response = self.client.post(
            reverse("blogs:register"),
            {
                "username": "carol",
                "password1": "carolpw12345",
                "password2": "carolpw12345",
            },
        )
        self.assertRedirects(response, reverse("blogs:home"))
        self.assertTrue(User.objects.filter(username="carol").exists())
        # the new user is logged in right away
        self.assertContains(self.client.get(reverse("blogs:home")), reverse("blogs:new_post"))

    def test_register_rejects_mismatched_passwords(self):
        response = self.client.post(
            reverse("blogs:register"),
            {
                "username": "carol",
                "password1": "carolpw12345",
                "password2": "different12345",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="carol").exists())

    def test_login_and_logout(self):
        User.objects.create_user("alice", password="alicepw12345")
        response = self.client.post(
            reverse("blogs:login"), {"username": "alice", "password": "alicepw12345"}
        )
        self.assertRedirects(response, reverse("blogs:home"))
        response = self.client.post(reverse("blogs:logout"))
        self.assertRedirects(response, reverse("blogs:home"))
        # after logging out the New post button is gone
        self.assertNotContains(self.client.get(reverse("blogs:home")), reverse("blogs:new_post"))


class AdminTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(
            "admin", "admin@example.com", "adminpw12345"
        )
        self.alice = User.objects.create_user("alice", password="alicepw12345")

    def test_admin_changelist_lists_posts(self):
        BlogPost.objects.create(title="From the admin", text="short", owner=self.alice)
        self.client.force_login(self.admin)
        response = self.client.get(reverse("admin:blogs_blogpost_changelist"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "From the admin")

    def test_admin_can_add_post(self):
        self.client.force_login(self.admin)
        response = self.client.post(
            reverse("admin:blogs_blogpost_add"),
            {"title": "Admin post", "text": "short text", "owner": self.alice.pk},
        )
        self.assertEqual(response.status_code, 302)
        post = BlogPost.objects.get(title="Admin post")
        self.assertEqual(post.owner, self.alice)

    def test_non_staff_cannot_open_admin(self):
        self.client.force_login(self.alice)
        response = self.client.get(reverse("admin:blogs_blogpost_changelist"))
        self.assertEqual(response.status_code, 302)


class CsrfTests(TestCase):
    def test_post_without_csrf_token_is_rejected(self):
        alice = User.objects.create_user("alice", password="alicepw12345")
        client = Client(enforce_csrf_checks=True)
        client.force_login(alice)
        response = client.post(
            reverse("blogs:new_post"), {"title": "CSRF", "text": "x"}
        )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(BlogPost.objects.count(), 0)
