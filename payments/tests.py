from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class PaymentsPageTests(TestCase):
    def test_anonymous_user_is_redirected(self):
        self.assertRedirects(self.client.get(reverse("payments:index")), "/account/login/?next=/payments/")

    def test_authenticated_user_can_open_placeholder(self):
        user = get_user_model().objects.create_user(email="payment-user@example.com")
        self.client.force_login(user)
        response = self.client.get(reverse("payments:index"))
        self.assertContains(response, "does not collect payment information")
        self.assertTemplateUsed(response, "payments/index.html")
