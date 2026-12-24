"""Project URL configuration."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
admin.site.site_header = "Class Assignment Help | Administration"
admin.site.site_title = "Class Assignment Help Admin"
admin.site.index_title = "Management Overview"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("account/", include("customers.urls")),
    path("orders/", include("orders.urls")),
    path("dashboard/", include("dashboard.urls")),
    path("payments/", include("payments.urls")),
    path("contact/", include("contact.urls")),
    path("", include("content.urls")),
]

# Django's development media helper must never serve private_media.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
