from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class OrdersPageTests(TestCase):
    def test_anonymous_user_is_redirected(self):
        self.assertRedirects(self.client.get(reverse("orders:index")), "/account/login/?next=/orders/")

    def test_authenticated_user_can_open_placeholder(self):
        user = get_user_model().objects.create_user(email="order-user@example.com")
        self.client.force_login(user)
        response = self.client.get(reverse("orders:index"))
        self.assertContains(response, "No orders can be submitted yet.")
        self.assertTemplateUsed(response, "orders/index.html")
