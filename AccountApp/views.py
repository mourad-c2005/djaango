from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.views.generic import ListView

from AppointmentApp.models import Appointment
from AccountApp.models import Doctor, Patient


def bonjour(request, classe):
    return HttpResponse(f"Bonjour {classe}")


class ListMedecin(ListView):
    model = Doctor
    template_name = "AccountApp/doctor_list.html"
    context_object_name = "medecins"

    def get_queryset(self):
        return Doctor.objects.prefetch_related("specialties").order_by("username")


def DetailMedecin(request, pk):
    medecin = get_object_or_404(
        Doctor.objects.prefetch_related("specialties"),
        pk=pk,
    )
    rendez_vous = Appointment.objects.filter(doctor=medecin).select_related(
        "patient"
    )
    return render(
        request,
        "AccountApp/doctor_detail.html",
        {"medecin": medecin, "rendez_vous": rendez_vous},
    )


class ListPatient(ListView):
    model = Patient
    template_name = "AccountApp/patient_list.html"
    context_object_name = "patients"
