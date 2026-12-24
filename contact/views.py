from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_http_methods, require_safe

from .forms import ContactEnquiryForm
from .models import ContactEnquiry


# Public contact enquiry submission
@sensitive_post_parameters()
@never_cache
@csrf_protect
@require_http_methods(["GET", "POST"])
def index(request):

    if request.method == "POST":

        form = ContactEnquiryForm(request.POST)

        if form.is_valid():

            enquiry = form.save(commit=False)

            if request.user.is_authenticated:
                enquiry.customer = request.user

            enquiry.save()

            messages.success(
                request,
                "Your enquiry has been submitted successfully."
            )

            return redirect("contact:index")

    else:

        initial_data = {}

        if request.user.is_authenticated:
            initial_data = {
                "full_name": request.user.get_full_name(),
                "email": request.user.email,
            }

        form = ContactEnquiryForm(initial=initial_data)

    return render(
        request,
        "contact/index.html",
        {"form": form},
    )


# Customer enquiry listing
@never_cache
@login_required
@require_safe
def my_enquiries(request):

    enquiries = ContactEnquiry.objects.filter(
        customer=request.user
    ).order_by("-created_at", "-pk")

    stats = enquiries.aggregate(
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

    paginator = Paginator(enquiries, 10)

    page_obj = paginator.get_page(
        request.GET.get("page")
    )

    context = {
        "stats": stats,
        "page_obj": page_obj,
    }

    return render(
        request,
        "contact/my_enquiries.html",
        context,
    )


# Secure enquiry details
@never_cache
@login_required
@require_safe
def enquiry_detail(request, pk):

    enquiry = get_object_or_404(
        ContactEnquiry,
        pk=pk,
        customer=request.user,
    )

    return render(
        request,
        "contact/enquiry_detail.html",
        {"enquiry": enquiry},
    )