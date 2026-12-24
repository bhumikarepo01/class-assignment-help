from django.apps import apps
from django.conf import settings
from django.contrib.staticfiles import finders
from django.test import SimpleTestCase
from django.urls import resolve, reverse
from rest_framework.settings import api_settings
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import IsAuthenticated


class WeekOneFoundationTests(SimpleTestCase):
    def test_all_project_apps_installed(self):
        for name in (
            "content", "customers", "orders", "dashboard", "payments", "contact",
            "rest_framework",
        ):
            with self.subTest(app=name):
                self.assertTrue(apps.is_installed(name))

    def test_home_page_and_shared_template(self):
        response = self.client.get(reverse("content:home"))
        self.assertContains(response, "Class Assignment Help")
        self.assertContains(response, "A clearer path to academic support.")
        for template in ("content/home.html", "base.html", "includes/navbar.html", "includes/footer.html"):
            self.assertTemplateUsed(response, template)

    def test_named_urls_resolve(self):
        for name, url in {
            "content:home": "/",
            "customers:index": "/account/",
            "customers:login": "/account/login/",
            "customers:logout": "/account/logout/",
            "orders:index": "/orders/",
            "payments:index": "/payments/",
            "dashboard:index": "/dashboard/",
            "contact:index": "/contact/",
            "admin:index": "/admin/",
        }.items():
            with self.subTest(route=name):
                self.assertEqual(reverse(name), url)
                self.assertEqual(resolve(url).view_name, name)

    def test_static_assets_exist(self):
        for asset in (
            "css/style.css", "js/main.js",
            "vendor/bootstrap/5.3.8/bootstrap.min.css",
            "vendor/bootstrap/5.3.8/bootstrap.bundle.min.js",
        ):
            with self.subTest(asset=asset):
                self.assertIsNotNone(finders.find(asset))

    def test_media_and_static_storage_are_separate(self):
        self.assertEqual(settings.MEDIA_ROOT, settings.BASE_DIR / "media")
        self.assertEqual(settings.PRIVATE_MEDIA_ROOT, settings.BASE_DIR / "private_media")
        self.assertNotEqual(settings.MEDIA_ROOT, settings.PRIVATE_MEDIA_ROOT)
        self.assertEqual(settings.STATIC_ROOT, settings.BASE_DIR / "staticfiles")
        self.assertEqual(settings.MEDIA_URL, "/media/")
        self.assertEqual(settings.STATIC_URL, "/static/")

    def test_drf_requires_session_authentication_by_default(self):
        self.assertEqual(api_settings.DEFAULT_AUTHENTICATION_CLASSES, [SessionAuthentication])
        self.assertEqual(api_settings.DEFAULT_PERMISSION_CLASSES, [IsAuthenticated])

    def test_unknown_page_returns_404(self):
        self.assertEqual(self.client.get("/does-not-exist/").status_code, 404)
