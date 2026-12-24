from django.test import SimpleTestCase
from django.urls import reverse


class ContactPageTests(SimpleTestCase):
    def test_contact_page_is_public(self):
        response = self.client.get(reverse("contact:index"))
        self.assertContains(response, "Contact")
        self.assertTemplateUsed(response, "contact/index.html")
