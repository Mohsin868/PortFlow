
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


User = get_user_model()


class AuthenticationTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="auth_test",
            password="SecureTest123!",
            role=User.Role.IMPORTER,
        )

    def test_login_page_loads(self):
        response = self.client.get(reverse("login"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Welcome Back")

    def test_valid_credentials_login_successfully(self):
        response = self.client.post(
            reverse("login"),
            {
                "username": "auth_test",
                "password": "SecureTest123!",
            },
        )

        self.assertRedirects(
            response,
            reverse("dashboard"),
        )

    def test_invalid_password_is_rejected(self):
        response = self.client.post(
            reverse("login"),
            {
                "username": "auth_test",
                "password": "WrongPassword123!",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            "Invalid username or password.",
        )

        self.assertNotIn(
            "_auth_user_id",
            self.client.session,
        )

    def test_inactive_user_cannot_login(self):
        self.user.is_active = False
        self.user.save()

        response = self.client.post(
            reverse("login"),
            {
                "username": "auth_test",
                "password": "SecureTest123!",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotIn(
            "_auth_user_id",
            self.client.session,
        )

    def test_authenticated_user_can_access_dashboard(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "auth_test")
        self.assertContains(response, "Importer")

    def test_anonymous_user_is_redirected_from_dashboard(self):
        response = self.client.get(reverse("dashboard"))

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('dashboard')}",
        )

    def test_logout_ends_user_session(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse("logout"))

        self.assertRedirects(
            response,
            reverse("login"),
        )

        self.assertNotIn(
            "_auth_user_id",
            self.client.session,
        )

    def test_login_redirects_to_safe_next_url(self):
        response = self.client.post(
            f"{reverse('login')}?next={reverse('dashboard')}",
            {
                "username": "auth_test",
                "password": "SecureTest123!",
                "next": reverse("dashboard"),
            },
        )

        self.assertRedirects(
            response,
            reverse("dashboard"),
        )

    def test_external_next_url_is_not_followed(self):
        response = self.client.post(
            f"{reverse('login')}?next=https://example.com",
            {
                "username": "auth_test",
                "password": "SecureTest123!",
                "next": "https://example.com",
            },
        )

        self.assertRedirects(
            response,
            reverse("dashboard"),
        )
