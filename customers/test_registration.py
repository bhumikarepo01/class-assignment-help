from urllib.parse import urlsplit

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse


User = get_user_model()


class CustomerRegistrationTests(TestCase):

    def setUp(self):
        self.url = reverse("customers:register")

        self.valid_data = {
            "first_name": "Test",
            "last_name": "Customer",
            "email": "student@example.com",
            "phone_number": "+919876543210",
            "password1": "SecureDemo#8246",
            "password2": "SecureDemo#8246",
        }

    def test_registration_page_loads(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

    def test_successful_registration(self):
        response = self.client.post(
            self.url,
            self.valid_data,
        )

        self.assertEqual(response.status_code, 302)

        self.assertEqual(
            urlsplit(response.url).path,
            reverse("customers:login"),
        )

        user = User.objects.get(
            email=self.valid_data["email"]
        )

        self.assertEqual(user.first_name, "Test")
        self.assertEqual(
            user.phone_number,
            "+919876543210",
        )

        self.assertNotEqual(
            user.password,
            self.valid_data["password1"],
        )

        self.assertTrue(
            user.check_password(
                self.valid_data["password1"]
            )
        )

    def test_duplicate_email_rejected(self):
        first_response = self.client.post(
            self.url,
            self.valid_data,
        )

        self.assertEqual(first_response.status_code, 302)

        duplicate_data = {
            **self.valid_data,
            "email": "STUDENT@EXAMPLE.COM",
        }

        response = self.client.post(
            self.url,
            duplicate_data,
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(User.objects.count(), 1)

        self.assertIn(
            "email",
            response.context["form"].errors,
        )

    def test_invalid_registration_data(self):
        invalid_cases = [
            {"email": "invalid-email"},
            {"phone_number": "abc123"},
            {"password2": "DifferentPassword#123"},
            {"password1": "123", "password2": "123"},
            {"first_name": ""},
        ]

        for invalid_data in invalid_cases:

            with self.subTest(data=invalid_data):

                response = self.client.post(
                    self.url,
                    {
                        **self.valid_data,
                        **invalid_data,
                    },
                )

                self.assertEqual(
                    response.status_code, 200
                )

                self.assertFalse(
                    response.context["form"].is_valid()
                )

                self.assertEqual(
                    User.objects.count(), 0
                )

    def test_privilege_escalation_prevented(self):
        data = {
            **self.valid_data,
            "is_staff": True,
            "is_superuser": True,
            "is_active": False,
        }

        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, 302)

        user = User.objects.get(
            email=self.valid_data["email"]
        )

        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertTrue(user.is_active)

    def test_registration_csrf_protection(self):
        client = Client(enforce_csrf_checks=True)

        response = client.post(
            self.url,
            self.valid_data,
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(User.objects.count(), 0)

    def test_external_redirect_is_blocked(self):
        data = {
            **self.valid_data,
            "next": "https://example.com",
        }

        response = self.client.post(
            self.url,
            data,
        )

        self.assertEqual(response.status_code, 302)

        self.assertEqual(
            response.url,
            reverse("customers:login"),
        )