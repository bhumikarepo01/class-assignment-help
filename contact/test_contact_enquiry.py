from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from .models import ContactEnquiry


class ContactEnquiryTests(TestCase):

    def setUp(self):
        self.url = reverse("contact:index")

        self.valid_data = {
            "full_name": "Test Customer",
            "email": "customer@example.com",
            "subject": "Django project help",
            "message": "I need help understanding Django models.",
        }

    def test_contact_page_loads(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "csrfmiddlewaretoken")

    def test_valid_enquiry_submission(self):
        response = self.client.post(
            self.url,
            self.valid_data,
        )

        self.assertRedirects(
            response,
            self.url,
            fetch_redirect_response=False,
        )

        self.assertEqual(
            ContactEnquiry.objects.count(), 1
        )

        enquiry = ContactEnquiry.objects.get()

        self.assertEqual(
            enquiry.email,
            self.valid_data["email"],
        )

        self.assertEqual(
            enquiry.status,
            ContactEnquiry.Status.NEW,
        )

    def test_invalid_email(self):
        data = {
            **self.valid_data,
            "email": "invalid-email",
        }

        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "email",
            response.context["form"].errors,
        )

        self.assertEqual(
            ContactEnquiry.objects.count(), 0
        )

    def test_empty_form(self):
        response = self.client.post(self.url, {})

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            response.context["form"].is_valid()
        )

        self.assertEqual(
            ContactEnquiry.objects.count(), 0
        )

    def test_status_manipulation_is_ignored(self):
        data = {
            **self.valid_data,
            "status": "resolved",
        }

        self.client.post(self.url, data)

        enquiry = ContactEnquiry.objects.get()

        self.assertEqual(
            enquiry.status,
            ContactEnquiry.Status.NEW,
        )

    def test_csrf_protection(self):
        client = Client(enforce_csrf_checks=True)

        response = client.post(
            self.url,
            self.valid_data,
        )

        self.assertEqual(response.status_code, 403)

        self.assertEqual(
            ContactEnquiry.objects.count(), 0
        )

    def test_customer_cannot_access_admin_enquiries(self):
        user = get_user_model().objects.create_user(
            email="student@example.com",
            password="TestPassword123!",
        )

        self.client.force_login(user)

        response = self.client.get(
            reverse("admin:contact_contactenquiry_changelist")
        )

        self.assertEqual(response.status_code, 302)

        self.assertTrue(
            response.url.startswith(reverse("admin:login"))
        )