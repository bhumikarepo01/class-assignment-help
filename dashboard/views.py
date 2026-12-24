from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q
from django.shortcuts import render
from django.views.decorators.cache import never_cache

from contact.models import ContactEnquiry


@never_cache
@login_required
def index(request):

    # Restrict access before retrieving management data.
    if not request.user.is_superuser:
        raise PermissionDenied

    User = get_user_model()

    customer_count = User.objects.filter(
        is_staff=False,
        is_superuser=False,
    ).count()

    enquiry_counts = ContactEnquiry.objects.aggregate(

        total=Count("pk"),

        new=Count(
            "pk",
            filter=Q(status=ContactEnquiry.Status.NEW),
        ),

        in_progress=Count(
            "pk",
            filter=Q(status=ContactEnquiry.Status.IN_PROGRESS),
        ),

        resolved=Count(
            "pk",
            filter=Q(status=ContactEnquiry.Status.RESOLVED),
        ),

    )

    context = {
        "customer_count": customer_count,
        "enquiry_counts": enquiry_counts,
    }

    return render(
        request,
        "dashboard/index.html",
        context,
    )