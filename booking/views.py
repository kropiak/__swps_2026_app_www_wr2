from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, render

from .models import Specialist, Specialization


def specialist_list(request: HttpRequest) -> HttpResponse:
    selected_mode = request.GET.get("mode")
    specialists = Specialist.objects.prefetch_related("specializations").all()

    if selected_mode in ("online", "stacjonarnie", "hybrydowo"):
        specialists = specialists.filter(mode=selected_mode)
    
    return render(
        request,
        "booking/specialist_list.html",
        {"specialists": specialists,
          "selected_mode": selected_mode,},
    )


def specialist_detail(request: HttpRequest, pk: int) -> HttpResponse:
    specialist = get_object_or_404(Specialist, pk=pk)
    free_appointments = specialist.appointments.filter(status="free").order_by(
        "starts_at"
    )
    reviews = specialist.reviews.order_by("-created_at")
    return render(
        request,
        "booking/specialist_detail.html",
        {
            "specialist": specialist,
            "free_appointments": free_appointments,
            "reviews": reviews,
        },
    )


def specialization_list(request: HttpRequest) -> HttpResponse:
    specializations = Specialization.objects.prefetch_related("specialists").all()
    return render(
            request,
            "booking/specialization_list.html",
            {"specializations": specializations},
        )