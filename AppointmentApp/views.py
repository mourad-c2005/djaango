from django.http import Http404, HttpResponseNotAllowed, HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from AccountApp.models import Patient
from AppointmentApp.forms import AppointmentCreateForm, AppointmentUpdateForm
from AppointmentApp.models import Appointment


class ListRendezVous(ListView):
    model = Appointment
    template_name = "AppointmentApp/appointment_list.html"
    context_object_name = "rendez_vous"
    queryset = Appointment.objects.select_related("doctor", "patient")


class DetailRendezVous(DetailView):
    model = Appointment
    template_name = "AppointmentApp/appointment_detail.html"
    context_object_name = "rdv"
    queryset = Appointment.objects.select_related("doctor", "patient")


def rendez_vous_par_statut(request, status):
    statuses = {
        "en-attente": Appointment.Status.PENDING,
        "confirme": Appointment.Status.CONFIRMED,
        "annule": Appointment.Status.CANCELLED,
    }
    if status not in statuses:
        raise Http404
    rendez_vous = Appointment.objects.filter(status=statuses[status]).select_related(
        "doctor", "patient"
    )
    return render(
        request,
        "AppointmentApp/appointments_by_status.html",
        {"rendez_vous": rendez_vous, "status": status},
    )


def MesRdv(request, patient_id):
    patient = get_object_or_404(Patient, pk=patient_id)
    rendez_vous = Appointment.objects.filter(patient=patient).select_related(
        "doctor"
    ).order_by("appointment_date")
    return render(
        request,
        "AppointmentApp/my_appointments.html",
        {"patient": patient, "rendez_vous": rendez_vous},
    )


def DetailRdv(request, patient_id, rdv_id):
    rdv = get_object_or_404(
        Appointment.objects.select_related("doctor", "patient"),
        pk=rdv_id,
        patient_id=patient_id,
    )
    return render(
        request,
        "AppointmentApp/patient_appointment_detail.html",
        {"rdv": rdv},
    )


class UpdateRdv(UpdateView):
    model = Appointment
    form_class = AppointmentUpdateForm
    template_name = "AppointmentApp/appointment_form.html"

    def get_queryset(self):
        return Appointment.objects.filter(
            patient_id=self.kwargs["patient_id"],
            status=Appointment.Status.PENDING,
        )

    def get_success_url(self):
        return reverse("mes_rdv", kwargs={"patient_id": self.kwargs["patient_id"]})


def AnnulerRdv(request, patient_id, rdv_id):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    rdv = get_object_or_404(
        Appointment,
        pk=rdv_id,
        patient_id=patient_id,
    )
    if rdv.status != Appointment.Status.CANCELLED:
        rdv.status = Appointment.Status.CANCELLED
        rdv.save(update_fields=("status", "updated_at"))
    return HttpResponseRedirect(reverse("mes_rdv", kwargs={"patient_id": patient_id}))


class DeleteRdv(DeleteView):
    model = Appointment
    template_name = "AppointmentApp/appointment_confirm_delete.html"
    success_url = reverse_lazy("liste_patients")

    def get_queryset(self):
        return Appointment.objects.filter(patient_id=self.kwargs["patient_id"])


class PrendreRdv(CreateView):
    model = Appointment
    form_class = AppointmentCreateForm
    template_name = "AppointmentApp/appointment_form.html"

    def form_valid(self, form):
        form.instance.patient = get_object_or_404(
            Patient,
            pk=self.kwargs["patient_id"],
        )
        form.instance.status = Appointment.Status.PENDING
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("mes_rdv", kwargs={"patient_id": self.kwargs["patient_id"]})
