from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.models import Permission
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import Client, TestCase
from django.urls import reverse

from .forms import CustomUserCreationForm

User = get_user_model()
TEST_PASSWORD = "local-test-only!A7z4r2"


class UserModelTests(TestCase):
    def test_user_creation_hashes_password_and_normalizes_email(self):
        user = User.objects.create_user("  Student@EXAMPLE.COM  ", TEST_PASSWORD)
        self.assertEqual(user.email, "student@example.com")
        self.assertNotEqual(user.password, TEST_PASSWORD)
        self.assertTrue(user.check_password(TEST_PASSWORD))
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_email_required_and_validated(self):
        with self.assertRaises(ValueError):
            User.objects.create_user("", TEST_PASSWORD)
        with self.assertRaises(ValidationError):
            User.objects.create_user("not-an-email", TEST_PASSWORD)

    def test_duplicate_email_is_rejected_by_database(self):
        User.objects.create_user("student@example.com", TEST_PASSWORD)
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.bulk_create([User(email="STUDENT@example.com")])

    def test_phone_format_validation(self):
        user = User(email="student@example.com", phone_number="123-abc")
        user.set_password(TEST_PASSWORD)
        with self.assertRaises(ValidationError):
            user.full_clean()
        user.phone_number = "+919876543210"
        user.full_clean()

    def test_email_based_authentication_and_inactive_user(self):
        user = User.objects.create_user("student@example.com", TEST_PASSWORD)
        self.assertEqual(authenticate(email="STUDENT@EXAMPLE.COM", password=TEST_PASSWORD), user)
        self.assertIsNone(authenticate(email=user.email, password="wrong-password"))
        user.is_active = False
        user.save(update_fields=["is_active"])
        self.assertIsNone(authenticate(email=user.email, password=TEST_PASSWORD))

    def test_superuser_flags_are_validated(self):
        root = User.objects.create_superuser("admin@example.com", TEST_PASSWORD)
        self.assertTrue(root.is_staff and root.is_superuser and root.is_active)
        for field in ("is_staff", "is_superuser", "is_active"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                User.objects.create_superuser("other@example.com", TEST_PASSWORD, **{field: False})

    def test_admin_form_rejects_weak_password(self):
        form = CustomUserCreationForm(data={
            "email": "student@example.com",
            "password1": "123",
            "password2": "123",
        })
        self.assertFalse(form.is_valid())

    def test_admin_form_rejects_case_insensitive_duplicate(self):
        User.objects.create_user("student@example.com", TEST_PASSWORD)
        form = CustomUserCreationForm(data={
            "email": "Student@EXAMPLE.COM",
            "password1": TEST_PASSWORD,
            "password2": TEST_PASSWORD,
        })
        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)


class SessionAndAdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.customer = User.objects.create_user("customer@example.com", TEST_PASSWORD)
        cls.admin = User.objects.create_superuser("root@example.com", TEST_PASSWORD)
        cls.staff = User.objects.create_user("staff@example.com", TEST_PASSWORD, is_staff=True)
        cls.staff.user_permissions.set(Permission.objects.filter(codename__in=[
            "view_user", "add_user", "change_user", "delete_user", "change_group", "view_group",
        ]))

    def test_account_redirects_anonymous_user(self):
        self.assertRedirects(self.client.get(reverse("customers:index")),
                             "/account/login/?next=/account/")

    def test_login_logout_and_csrf(self):
        client = Client(enforce_csrf_checks=True)
        login = reverse("customers:login")
        logout = reverse("customers:logout")
        data = {"username": "CUSTOMER@example.com", "password": TEST_PASSWORD}
        self.assertEqual(client.post(login, data).status_code, 403)
        self.assertEqual(client.get(login).status_code, 200)
        data["csrfmiddlewaretoken"] = client.cookies["csrftoken"].value
        self.assertRedirects(client.post(login, data), reverse("customers:index"))
        self.assertContains(client.get(reverse("customers:index")), self.customer.email)
        self.assertEqual(client.get(logout).status_code, 405)
        self.assertEqual(client.post(logout).status_code, 403)
        self.assertRedirects(client.post(logout, {
            "csrfmiddlewaretoken": client.cookies["csrftoken"].value,
        }), reverse("content:home"))
        self.assertRedirects(client.get(reverse("customers:index")), "/account/login/?next=/account/")

    def test_login_disallows_external_redirect(self):
        response = self.client.post(reverse("customers:login"), {
            "username": self.customer.email,
            "password": TEST_PASSWORD,
            "next": "https://example.org/",
        })
        self.assertRedirects(response, reverse("customers:index"))

    def test_superuser_can_use_admin_add_and_change_pages(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 200)
        self.assertEqual(self.client.get(reverse("admin:customers_user_add")).status_code, 200)
        self.assertEqual(self.client.get(reverse("admin:customers_user_change", args=[self.customer.pk])).status_code, 200)
        response = self.client.post(reverse("admin:customers_user_add"), {
            "email": "New@EXAMPLE.COM", "first_name": "New", "last_name": "Student",
            "phone_number": "+919876543210", "password1": TEST_PASSWORD, "password2": TEST_PASSWORD,
            "_save": "Save",
        })
        self.assertEqual(response.status_code, 302)
        created = User.objects.get(email="new@example.com")
        self.assertTrue(created.check_password(TEST_PASSWORD))
        self.assertFalse(created.is_staff or created.is_superuser)

    def test_customer_cannot_enter_admin(self):
        self.client.force_login(self.customer)
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 302)

    def test_staff_cannot_manage_user_or_group_privileges(self):
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(reverse("admin:customers_user_changelist")).status_code, 403)
        self.assertEqual(self.client.get(reverse("admin:customers_user_change", args=[self.admin.pk])).status_code, 403)
        self.assertEqual(self.client.get(reverse("admin:auth_group_changelist")).status_code, 403)
