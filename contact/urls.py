from django.urls import path

from . import views

app_name = "contact"

urlpatterns = [
    path(
        "",
        views.index,
        name="index",
    ),

    path(
        "my-enquiries/",
        views.my_enquiries,
        name="my_enquiries",
    ),

    path(
        "my-enquiries/<int:pk>/",
        views.enquiry_detail,
        name="enquiry_detail",
    ),
]