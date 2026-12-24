from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_http_methods

from .forms import CustomerRegistrationForm
from .models import User


@login_required
def account_home(request):
    return render(request, "customers/index.html")


def _safe_return_path(request):
    next_path = (
        request.POST.get("next", "")
        if request.method == "POST"
        else request.GET.get("next", "")
    )

    if (
        next_path.startswith("/")
        and not next_path.startswith("//")
        and url_has_allowed_host_and_scheme(
            next_path,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        )
    ):
        return next_path

    return ""


@sensitive_post_parameters()
@never_cache
@csrf_protect
@require_http_methods(["GET", "POST"])
def register(request):

    if request.user.is_authenticated:
        return redirect("customers:index")

    next_path = _safe_return_path(request)

    form = CustomerRegistrationForm(
        request.POST if request.method == "POST" else None
    )

    if request.method == "POST" and form.is_valid():

        email = form.cleaned_data["email"]

        try:
            with transaction.atomic():
                form.save()

        except IntegrityError:
            if User.objects.filter(email__iexact=email).exists():
                form.add_error(
                    "email",
                    "An account already exists with this email.",
                )
            else:
                raise

        else:
            messages.success(
                request,
                "Account created successfully. Please sign in.",
            )

            login_url = reverse("customers:login")

            if next_path:
                login_url += "?" + urlencode(
                    {"next": next_path}
                )

            return redirect(login_url)

    return render(
        request,
        "customers/register.html",
        {
            "form": form,
            "next": next_path,
        },
    )