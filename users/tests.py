from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core import mail
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from .models import Confirmation


class AccountTests(APITestCase):
    credentials = {
        "username": "student",
        "email": "student@example.com",
        "password": "My-bookmark-47@cactus",
    }

    def register(self):
        response = self.client.post(
            reverse("user-register"), self.credentials, format="json"
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertNotIn("password", response.data)
        self.assertNotIn("code", response.data)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, [self.credentials["email"]])
        code = mail.outbox[0].body.strip()
        self.assertRegex(code, r"^[0-9]{6}$")
        return code

    def login(self):
        data = {
            "username": self.credentials["username"],
            "password": self.credentials["password"],
        }
        return self.client.post(reverse("user-login"), data, format="json")

    def confirm(self, code, username=None):
        data = {"username": username or self.credentials["username"], "code": code}
        return self.client.post(reverse("user-confirm"), data, format="json")

    def test_registration_confirmation_and_login(self):
        code = self.register()
        user = get_user_model().objects.get(username=self.credentials["username"])
        self.assertFalse(user.is_active)
        self.assertTrue(user.check_password(self.credentials["password"]))
        self.assertNotEqual(user.confirmation.code_hash, code)
        self.assertEqual(self.login().status_code, 400)

        self.assertEqual(self.confirm(code, username="other").status_code, 400)
        self.assertEqual(self.confirm(code).status_code, 200)
        user.refresh_from_db()
        self.assertTrue(user.is_active)
        self.assertFalse(Confirmation.objects.filter(user=user).exists())
        self.assertEqual(self.confirm(code).status_code, 400)

        response = self.login()
        self.assertEqual(response.status_code, 200, response.data)
        token = response.data["token"]
        self.assertTrue(token)
        catalog = self.client.get(
            reverse("category-list"), HTTP_AUTHORIZATION=f"Token {token}"
        )
        self.assertEqual(catalog.status_code, 200)
        self.assertEqual(
            self.client.get(
                reverse("category-list"), HTTP_AUTHORIZATION="Token invalid"
            ).status_code,
            401,
        )

    def test_confirmation_rejects_expired_code(self):
        code = self.register()
        Confirmation.objects.update(expires_at=timezone.now() - timedelta(seconds=1))
        self.assertEqual(self.confirm(code).status_code, 400)
        self.assertFalse(get_user_model().objects.get().is_active)

    def test_wrong_code_consumes_an_attempt(self):
        code = self.register()
        Confirmation.objects.update(attempts_remaining=1)
        wrong_code = "000001" if code == "000000" else "000000"
        self.assertEqual(self.confirm(wrong_code).status_code, 400)
        self.assertEqual(Confirmation.objects.get().attempts_remaining, 0)
        self.assertEqual(self.confirm(code).status_code, 400)
        self.assertFalse(get_user_model().objects.get().is_active)

    def test_registration_validates_password_and_username(self):
        url = reverse("user-register")
        response = self.client.post(
            url, {**self.credentials, "password": "123456"}, format="json"
        )
        self.assertEqual(response.status_code, 400, response.data)
        self.assertIn("password", response.data)
        self.assertFalse(get_user_model().objects.exists())
        self.register()
        response = self.client.post(url, self.credentials, format="json")
        self.assertEqual(response.status_code, 400, response.data)
        self.assertIn("username", response.data)
