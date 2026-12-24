from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from contact.models import ContactEnquiry


User = get_user_model()


class DashboardStatisticsTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.admin = User.objects.create_superuser(
            email="admin@example.com",
            password="AdminTest#4826",
        )

        User.objects.create_user(
            email="customer1@example.com",
            password="CustomerTest#4826",
        )

        User.objects.create_user(
            email="customer2@example.com",
            password="CustomerTest#4826",
        )

        User.objects.create_user(
            email="staff@example.com",
            password="StaffTest#4826",
            is_staff=True,
        )

    def setUp(self):
        self.client.force_login(self.admin)
        self.url = reverse("dashboard:index")

    def create_enquiry(self, status):

        return ContactEnquiry.objects.create(
            full_name="Demo Customer",
            email="customer@example.com",
            subject="Django guidance",
            message="I need help understanding Django models.",
            status=status,
        )

    def test_customer_count_excludes_admin_and_staff(self):

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.context["customer_count"],
            2,
        )

    def test_empty_enquiry_statistics(self):

        response = self.client.get(self.url)

        self.assertEqual(
            response.context["enquiry_counts"],
            {
                "total": 0,
                "new": 0,
                "in_progress": 0,
                "resolved": 0,
            },
        )

    def test_enquiry_status_counts(self):

        self.create_enquiry(ContactEnquiry.Status.NEW)
        self.create_enquiry(ContactEnquiry.Status.NEW)
        self.create_enquiry(ContactEnquiry.Status.IN_PROGRESS)
        self.create_enquiry(ContactEnquiry.Status.RESOLVED)

        response = self.client.get(self.url)

        self.assertEqual(
            response.context["enquiry_counts"],
            {
                "total": 4,
                "new": 2,
                "in_progress": 1,
                "resolved": 1,
            },
        )

    def test_statistics_update_after_status_change(self):

        enquiry = self.create_enquiry(
            ContactEnquiry.Status.NEW
        )

        enquiry.status = ContactEnquiry.Status.RESOLVED
        enquiry.save()

        response = self.client.get(self.url)

        self.assertEqual(
            response.context["enquiry_counts"],
            {
                "total": 1,
                "new": 0,
                "in_progress": 0,
                "resolved": 1,
            },
        )