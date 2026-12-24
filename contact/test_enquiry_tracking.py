from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import ContactEnquiry


User = get_user_model()


class CustomerEnquiryTrackingTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.customer_a = User.objects.create_user(
            email="customer-a@example.com",
            password="TestOnlyPassword!524",
            first_name="Customer A",
            phone_number="+12025550101",
        )

        cls.customer_b = User.objects.create_user(
            email="customer-b@example.com",
            password="TestOnlyPassword!524",
            first_name="Customer B",
            phone_number="+12025550102",
        )

        cls.enquiry_a = ContactEnquiry.objects.create(
            customer=cls.customer_a,
            full_name="Customer A",
            email=cls.customer_a.email,
            subject="Customer A Django problem",
            message="I need help understanding Django authentication.",
            status=ContactEnquiry.Status.IN_PROGRESS,
            admin_response="We are reviewing your authentication issue.",
        )

        cls.enquiry_b = ContactEnquiry.objects.create(
            customer=cls.customer_b,
            full_name="Customer B",
            email=cls.customer_b.email,
            subject="Customer B private enquiry",
            message="I need database guidance.",
        )

        cls.anonymous_enquiry = ContactEnquiry.objects.create(
            full_name="Anonymous visitor",
            email=cls.customer_a.email,
            subject="Anonymous private enquiry",
            message="I need general Python guidance.",
        )

    def submission_data(self, **overrides):

        data = {
            "full_name": "Test Customer",
            "email": "test@example.com",
            "subject": "New test enquiry",
            "message": "Please provide Django project guidance.",
        }

        data.update(overrides)

        return data

    # ENQ01 - Customer ownership

    def test_authenticated_submission_assigns_customer(self):

        self.client.force_login(self.customer_a)

        response = self.client.post(
            reverse("contact:index"),
            self.submission_data(),
        )

        self.assertRedirects(response, reverse("contact:index"))

        enquiry = ContactEnquiry.objects.get(
            subject="New test enquiry"
        )

        self.assertEqual(enquiry.customer, self.customer_a)
        self.assertEqual(enquiry.status, ContactEnquiry.Status.NEW)
        self.assertEqual(enquiry.admin_response, "")

    # ENQ02 - Anonymous submission

    def test_anonymous_submission_does_not_assign_by_email(self):

        response = self.client.post(
            reverse("contact:index"),
            self.submission_data(
                email=self.customer_a.email
            ),
        )

        self.assertRedirects(response, reverse("contact:index"))

        enquiry = ContactEnquiry.objects.get(
            subject="New test enquiry"
        )

        self.assertIsNone(enquiry.customer)

    # ENQ03 - Tampered form data

    def test_customer_cannot_manipulate_protected_fields(self):

        self.client.force_login(self.customer_a)

        response = self.client.post(
            reverse("contact:index"),
            self.submission_data(
                email=self.customer_b.email,
                customer=self.customer_b.pk,
                customer_id=self.customer_b.pk,
                status=ContactEnquiry.Status.RESOLVED,
                admin_response="Unauthorized response",
            ),
        )

        self.assertRedirects(response, reverse("contact:index"))

        enquiry = ContactEnquiry.objects.get(
            subject="New test enquiry"
        )

        self.assertEqual(enquiry.customer, self.customer_a)
        self.assertEqual(enquiry.status, ContactEnquiry.Status.NEW)
        self.assertEqual(enquiry.admin_response, "")

    # ENQ04 - Invalid submission

    def test_invalid_customer_submission_is_rejected(self):

        self.client.force_login(self.customer_a)

        initial_count = ContactEnquiry.objects.count()

        response = self.client.post(
            reverse("contact:index"),
            self.submission_data(
                email="invalid-email",
                message="",
            ),
        )

        self.assertEqual(response.status_code, 200)

        self.assertTrue(response.context["form"].errors)

        self.assertEqual(
            ContactEnquiry.objects.count(),
            initial_count,
        )

    # ENQ05 - Authentication required

    def test_anonymous_users_cannot_access_private_pages(self):

        urls = [
            reverse("contact:my_enquiries"),
            reverse(
                "contact:enquiry_detail",
                kwargs={"pk": self.enquiry_a.pk},
            ),
        ]

        for url in urls:

            with self.subTest(url=url):

                response = self.client.get(url)

                self.assertEqual(response.status_code, 302)

                self.assertIn(
                    reverse("customers:login"),
                    response["Location"],
                )

    # ENQ06 - Customer data isolation

    def test_customer_list_displays_only_owned_enquiries(self):

        self.client.force_login(self.customer_a)

        response = self.client.get(
            reverse("contact:my_enquiries")
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(response, self.enquiry_a.subject)

        self.assertNotContains(response, self.enquiry_b.subject)

        self.assertNotContains(
            response,
            self.anonymous_enquiry.subject,
        )

        self.assertEqual(response.context["stats"]["total"], 1)

        self.assertEqual(
            response.context["stats"]["in_progress"],
            1,
        )

    # ENQ07 - Own enquiry details

    def test_customer_can_view_own_enquiry_and_response(self):

        self.client.force_login(self.customer_a)

        response = self.client.get(
            reverse(
                "contact:enquiry_detail",
                kwargs={"pk": self.enquiry_a.pk},
            )
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response,
            self.enquiry_a.reference,
        )

        self.assertContains(
            response,
            self.enquiry_a.message,
        )

        self.assertContains(
            response,
            self.enquiry_a.admin_response,
        )

        self.assertContains(response, "In progress")

    # ENQ08 - Other customer's enquiry

    def test_customer_cannot_view_another_customers_enquiry(self):

        self.client.force_login(self.customer_a)

        response = self.client.get(
            reverse(
                "contact:enquiry_detail",
                kwargs={"pk": self.enquiry_b.pk},
            )
        )

        self.assertEqual(response.status_code, 404)

    # ENQ09 - Anonymous enquiry ownership

    def test_matching_email_does_not_grant_enquiry_access(self):

        self.client.force_login(self.customer_a)

        response = self.client.get(
            reverse(
                "contact:enquiry_detail",
                kwargs={"pk": self.anonymous_enquiry.pk},
            )
        )

        self.assertEqual(response.status_code, 404)

    # ENQ10 - Unauthorized changes

    def test_customer_cannot_modify_enquiry_through_private_views(self):

        self.client.force_login(self.customer_a)

        urls = [
            reverse("contact:my_enquiries"),
            reverse(
                "contact:enquiry_detail",
                kwargs={"pk": self.enquiry_a.pk},
            ),
        ]

        for url in urls:

            with self.subTest(url=url):

                response = self.client.post(
                    url,
                    {
                        "status": ContactEnquiry.Status.RESOLVED,
                        "admin_response": "Unauthorized response",
                    },
                )

                self.assertEqual(response.status_code, 405)

        self.enquiry_a.refresh_from_db()

        self.assertEqual(
            self.enquiry_a.status,
            ContactEnquiry.Status.IN_PROGRESS,
        )

        self.assertEqual(
            self.enquiry_a.admin_response,
            "We are reviewing your authentication issue.",
        )

    # ENQ11 - Empty state

    def test_empty_state_for_customer_without_enquiries(self):

        ContactEnquiry.objects.filter(
            customer=self.customer_a
        ).delete()

        self.client.force_login(self.customer_a)

        response = self.client.get(
            reverse("contact:my_enquiries")
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(response, "No enquiries yet")

        self.assertEqual(response.context["stats"]["total"], 0)

    # ENQ12 - Pagination

    def test_pagination_contains_only_owned_enquiries(self):

        for number in range(11):

            ContactEnquiry.objects.create(
                customer=self.customer_a,
                full_name="Customer A",
                email=self.customer_a.email,
                subject=f"Pagination enquiry {number}",
                message="Testing customer enquiry pagination.",
            )

        self.client.force_login(self.customer_a)

        url = reverse("contact:my_enquiries")

        first_page = self.client.get(url)
        second_page = self.client.get(url, {"page": 2})

        self.assertEqual(first_page.status_code, 200)
        self.assertEqual(second_page.status_code, 200)

        first_records = list(
            first_page.context["page_obj"].object_list
        )

        second_records = list(
            second_page.context["page_obj"].object_list
        )

        self.assertEqual(len(first_records), 10)
        self.assertEqual(len(second_records), 2)

        self.assertTrue(
            all(
                enquiry.customer_id == self.customer_a.pk
                for enquiry in first_records + second_records
            )
        )

        self.assertEqual(
            {enquiry.pk for enquiry in first_records}
            & {enquiry.pk for enquiry in second_records},
            set(),
        )

        self.assertEqual(
            first_page.context["stats"]["total"],
            12,
        )