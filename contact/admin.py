from django.contrib import admin

from .models import ContactEnquiry


@admin.register(ContactEnquiry)
class ContactEnquiryAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "full_name",
        "subject",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "created_at",
    )

    search_fields = (
        "full_name",
        "email",
        "subject",
    )

    readonly_fields = (
        "full_name",
        "email",
        "subject",
        "message",
        "created_at",
        "updated_at",
    )

    ordering = ("-created_at",)

    list_per_page = 20

    def has_add_permission(self, request):
        return False