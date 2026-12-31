from django.contrib.staticfiles import finders
from django.test import TestCase
from django.urls import reverse


class WeekTwoWebsiteTests(TestCase):

    def test_public_page_routes(self):
        routes = {
            "content:home": "/",
            "content:services": "/services/",
            "content:pricing": "/pricing/",
            "contact:index": "/contact/",
        }

        for name, expected_path in routes.items():
            with self.subTest(route=name):
                self.assertEqual(reverse(name), expected_path)

                response = self.client.get(expected_path)

                self.assertEqual(response.status_code, 200)

    def test_shared_website_layout(self):
        pages = [
            "content:home",
            "content:services",
            "content:pricing",
            "contact:index",
        ]

        for page in pages:
            with self.subTest(page=page):
                response = self.client.get(reverse(page))

                self.assertTemplateUsed(response, "base.html")
                self.assertTemplateUsed(
                    response, "includes/navbar.html"
                )
                self.assertTemplateUsed(
                    response, "includes/footer.html"
                )

    def test_required_homepage_sections(self):
        response = self.client.get(reverse("content:home"))

        section_ids = [
            "hero-title",
            "services",
            "benefits",
            "how-it-works",
            "pricing-preview",
            "faq",
        ]

        for section_id in section_ids:
            with self.subTest(section=section_id):
                self.assertContains(
                    response, f'id="{section_id}"'
                )

    def test_homepage_call_to_action_links(self):
        response = self.client.get(reverse("content:home"))

        html = response.content.decode()
        main_content = html.partition("<main")[2].partition(
            "</main>"
        )[0]

        required_links = [
            "content:services",
            "content:pricing",
            "customers:register",
            "customers:login",
            "orders:index",
            "contact:index",
            "contact:my_enquiries",
        ]

        for name in required_links:
            with self.subTest(link=name):
                self.assertIn(
                    f'href="{reverse(name)}"',
                    main_content,
                )

    def test_faq_preview(self):
        response = self.client.get(reverse("content:home"))

        self.assertContains(response, "<details>", count=6)
        self.assertContains(response, "<summary>", count=6)

    def test_required_static_assets(self):
        assets = [
            "css/home.css",
            "css/public-pages.css",
            "css/theme.css",
            "js/main.js",
            "images/study-together.jpg",
            "vendor/bootstrap/5.3.8/bootstrap.min.css",
            "vendor/bootstrap/5.3.8/bootstrap.bundle.min.js",
        ]

        for asset in assets:
            with self.subTest(asset=asset):
                self.assertIsNotNone(
                    finders.find(asset),
                    f"Missing static asset: {asset}",
                )

    def test_services_and_pricing_are_read_only(self):
        pages = [
            "content:services",
            "content:pricing",
        ]

        for page in pages:
            with self.subTest(page=page):
                url = reverse(page)

                self.assertEqual(
                    self.client.get(url).status_code, 200
                )

                self.assertEqual(
                    self.client.head(url).status_code, 200
                )

                self.assertEqual(
                    self.client.post(url).status_code, 405
                )

    def test_anonymous_user_cannot_access_orders(self):
        response = self.client.get(reverse("orders:index"))

        expected_url = (
            reverse("customers:login")
            + "?next="
            + reverse("orders:index")
        )

        self.assertRedirects(
            response,
            expected_url,
            fetch_redirect_response=False,
        )