from django.shortcuts import render
from django.views.decorators.http import require_safe


def home(request):
    return render(request, "content/home.html")


@require_safe
def services(request):
    return render(request, "content/services.html")


@require_safe
def pricing(request):
    return render(request, "content/pricing.html")