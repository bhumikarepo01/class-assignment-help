from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class DashboardPageTests(TestCase):
    def test_anonymous_user_redirected_to_login(self):
        self.assertRedirects(self.client.get(reverse("dashboard:index")), "/account/login/?next=/dashboard/")

    def test_regular_customers_and_staff_are_forbidden(self):
        for staff in (False, True):
            with self.subTest(is_staff=staff):
                user = get_user_model().objects.create_user(f"user-{staff}@example.com", is_staff=staff)
                self.client.force_login(user)
                self.assertEqual(self.client.get(reverse("dashboard:index")).status_code, 403)

    def test_superuser_can_view_dashboard(self):
        root = get_user_model().objects.create_superuser("root@example.com")
        self.client.force_login(root)
        response = self.client.get(reverse("dashboard:index"))
        self.assertContains(response, "Management dashboard")
        self.assertTemplateUsed(response, "dashboard/index.html")
