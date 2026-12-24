from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import Client, TestCase
from django.urls import reverse

from .models import ContactEnquiry


User = get_user_model()


class EnquiryAdminTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.customer = User.objects.create_user(
            email="customer@example.com",
            password="TestOnlyPassword!524",
            first_name="Test Customer",
            phone_number="+12025550101",
        )

        cls.staff = User.objects.create_user(
            email="staff@example.com",
            password="TestOnlyPassword!524",
            first_name="Test Staff",
            phone_number="+12025550102",
        )

        cls.staff.is_staff = True

        cls.staff.save(update_fields=["is_staff"])

        cls.admin_user = User.objects.create_superuser(
            email="admin@example.com",
            password="TestOnlyPassword!524",
            first_name="Test Admin",
            phone_number="+12025550103",
        )

        cls.enquiry = ContactEnquiry.objects.create(
            customer=cls.customer,
            full_name="Test Customer",
            email=cls.customer.email,
            subject="Django authentication issue",
            message="Please help me understand authentication.",
        )

        cls.view_permission = Permission.objects.get(
            content_type__app_label="contact",
            codename="view_contactenquiry",
        )

        cls.change_permission = Permission.objects.get(
            content_type__app_label="contact",
            codename="change_contactenquiry",
        )

    def admin_url(self):

        return reverse(
            "admin:contact_contactenquiry_change",
            args=[self.enquiry.pk],
        )

    def customer_url(self):

        return reverse(
            "contact:enquiry_detail",
            args=[self.enquiry.pk],
        )

    def update_data(self, **overrides):

        data = {
            "status": ContactEnquiry.Status.RESOLVED,
            "admin_response": "Your enquiry has been reviewed.",
            "_save": "Save",
        }

        data.update(overrides)

        return data

    def assert_enquiry_unchanged(self):

        self.enquiry.refresh_from_db()

        self.assertEqual(
            self.enquiry.status,
            ContactEnquiry.Status.NEW,
        )

        self.assertEqual(
            self.enquiry.admin_response,
            "",
        )

        self.assertEqual(
            self.enquiry.customer_id,
            self.customer.pk,
        )

    # ENQ13 - Normal customer cannot modify admin data

    def test_customer_cannot_modify_enquiry_in_admin(self):

        self.client.force_login(self.customer)

        response = self.client.post(
            self.admin_url(),
            self.update_data(),
        )

        self.assertEqual(response.status_code, 302)

        self.assertIn(
            reverse("admin:login"),
            response["Location"],
        )

        self.assert_enquiry_unchanged()

    # ENQ14 - Unauthorized staff

    def test_staff_without_permissions_cannot_access_enquiry(self):

        self.client.force_login(self.staff)

        response = self.client.get(self.admin_url())

        self.assertEqual(response.status_code, 403)

        response = self.client.post(
            self.admin_url(),
            self.update_data(),
        )

        self.assertEqual(response.status_code, 403)

        self.assert_enquiry_unchanged()

    # ENQ15 - View-only permission

    def test_view_only_staff_cannot_modify_enquiry(self):

        self.staff.user_permissions.add(
            self.view_permission
        )

        self.client.force_login(self.staff)

        response = self.client.get(self.admin_url())

        self.assertEqual(response.status_code, 200)

        response = self.client.post(
            self.admin_url(),
            self.update_data(),
        )

        self.assertEqual(response.status_code, 403)

        self.assert_enquiry_unchanged()

    # ENQ16 - Authorized staff and protected fields

    def test_authorized_staff_can_update_management_fields(self):

        self.staff.user_permissions.add(
            self.change_permission
        )

        self.client.force_login(self.staff)

        response = self.client.post(
            self.admin_url(),
            self.update_data(
                customer=self.staff.pk,
                customer_id=self.staff.pk,
                full_name="Changed name",
                email="changed@example.com",
                subject="Changed subject",
                message="Changed original message",
            ),
        )

        self.assertEqual(response.status_code, 302)

        self.enquiry.refresh_from_db()

        self.assertEqual(
            self.enquiry.status,
            ContactEnquiry.Status.RESOLVED,
        )

        self.assertEqual(
            self.enquiry.admin_response,
            "Your enquiry has been reviewed.",
        )

        # Original enquiry information must remain protected.

        self.assertEqual(
            self.enquiry.customer_id,
            self.customer.pk,
        )

        self.assertEqual(
            self.enquiry.full_name,
            "Test Customer",
        )

        self.assertEqual(
            self.enquiry.email,
            self.customer.email,
        )

        self.assertEqual(
            self.enquiry.subject,
            "Django authentication issue",
        )

        self.assertEqual(
            self.enquiry.message,
            "Please help me understand authentication.",
        )

    # ENQ17 - Complete administrator-to-customer lifecycle

    def test_customer_can_see_administrator_updates(self):

        self.client.force_login(self.admin_user)

        response = self.client.post(
            self.admin_url(),
            self.update_data(),
        )

        self.assertEqual(response.status_code, 302)

        self.client.force_login(self.customer)

        response = self.client.get(self.customer_url())

        self.assertEqual(response.status_code, 200)

        self.assertContains(response, "Resolved")

        self.assertContains(
            response,
            "Your enquiry has been reviewed.",
        )

        listing = self.client.get(
            reverse("contact:my_enquiries")
        )

        self.assertEqual(listing.status_code, 200)

        self.assertEqual(
            listing.context["stats"]["resolved"],
            1,
        )

        self.assertEqual(
            listing.context["stats"]["new"],
            0,
        )

    # ENQ18 - Invalid status validation

    def test_admin_rejects_invalid_status(self):

        self.client.force_login(self.admin_user)

        response = self.client.post(
            self.admin_url(),
            self.update_data(
                status="invalid-status"
            ),
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            "status",
            response.context["adminform"].form.errors,
        )

        self.assert_enquiry_unchanged()

    # ENQ19 - Response length validation

    def test_admin_rejects_excessively_long_response(self):

        self.client.force_login(self.admin_user)

        response = self.client.post(
            self.admin_url(),
            self.update_data(
                admin_response="A" * 5001
            ),
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn(
            "admin_response",
            response.context["adminform"].form.errors,
        )

        self.assert_enquiry_unchanged()

    # ENQ20 - CSRF protection

    def test_admin_update_requires_csrf_token(self):

        secure_client = Client(
            enforce_csrf_checks=True
        )

        secure_client.force_login(self.admin_user)

        response = secure_client.post(
            self.admin_url(),
            self.update_data(),
        )

        self.assertEqual(response.status_code, 403)

        self.assert_enquiry_unchanged()

    # ENQ21 - Stored XSS protection in customer view

    def test_admin_response_html_is_safely_escaped(self):

        payload = "<script>alert(1)</script>"

        self.client.force_login(self.admin_user)

        response = self.client.post(
            self.admin_url(),
            self.update_data(
                admin_response=payload
            ),
        )

        self.assertEqual(response.status_code, 302)

        self.client.force_login(self.customer)

        response = self.client.get(self.customer_url())

        self.assertEqual(response.status_code, 200)

        self.assertNotContains(response, payload)

        self.assertContains(
            response,
            "&lt;script&gt;alert(1)&lt;/script&gt;",
        )