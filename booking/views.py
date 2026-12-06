from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages

from .models import Specialist, Specialization, Appointment
from .forms import BookingForm, ReviewForm


def specialist_list(request: HttpRequest) -> HttpResponse:
    specialists = Specialist.objects.prefetch_related("specializations").all()
    selected_mode = request.GET.get("mode", "")
    if selected_mode in {"online", "stacjonarnie", "hybrydowo"}:
        specialists = specialists.filter(mode=selected_mode)
    return render(
        request,
        "booking/specialist_list.html",
        {
            "specialists": specialists,
            "selected_mode": selected_mode,
        },
    )


def specialist_detail(request: HttpRequest, pk: int) -> HttpResponse:
    specialist = get_object_or_404(Specialist, pk=pk)
    free_appointments = specialist.appointments.filter(status="free").order_by(
        "starts_at"
    )
    reviews = specialist.reviews.order_by("-created_at")

    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.specialist = specialist
            review.save()
            messages.success(request, "Dziękujemy! Twoja opinia została dodana.")
            return redirect("booking:specialist_detail", pk=specialist.pk)
    else:
        form = ReviewForm(initial={"rating": 5})

    return render(
        request,
        "booking/specialist_detail.html",
        {
            "specialist": specialist,
            "free_appointments": free_appointments,
            "reviews": reviews,
            "review_form": form,
        },
    )


def book_appointment(request: HttpRequest, pk: int) -> HttpResponse:
    appointment = get_object_or_404(Appointment, pk=pk, status="free")

    if request.method == "POST":
        form = BookingForm(request.POST, instance=appointment)
        if form.is_valid():
            booked = form.save(commit=False)
            booked.status = "booked"
            booked.save()
            termin = booked.starts_at.strftime("%Y-%m-%d %H:%M")
            messages.success(
                request,
                f"Wizyta u specjalisty {booked.specialist} ({termin}) została zarezerwowana!",
            )
            return redirect("booking:specialist_detail", pk=booked.specialist.pk)
    else:
        form = BookingForm(instance=appointment)

    return render(
        request,
        "booking/book_appointment.html",
        {
            "appointment": appointment,
            "specialist": appointment.specialist,
            "form": form,
        },
    )


def specialization_list(request: HttpRequest) -> HttpResponse:
    specializations = Specialization.objects.prefetch_related("specialists").all()
    return render(
            request,
            "booking/specialization_list.html",
            {"specializations": specializations},
        )