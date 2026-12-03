from django import forms

from AppointmentApp.models import Appointment


class AppointmentFormValidationMixin:
    def clean(self):
        cleaned_data = super().clean()
        appointment_date = cleaned_data.get("appointment_date")
        doctor = cleaned_data.get("doctor") or self.instance.doctor
        if appointment_date and doctor:
            conflicts = Appointment.objects.filter(
                doctor=doctor,
                appointment_date=appointment_date,
            )
            if self.instance.pk:
                conflicts = conflicts.exclude(pk=self.instance.pk)
            if conflicts.exists():
                self.add_error(
                    "appointment_date",
                    "Ce médecin a déjà un rendez-vous à cette date.",
                )
        return cleaned_data


class AppointmentCreateForm(AppointmentFormValidationMixin, forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ("doctor", "appointment_date", "reason")


class AppointmentUpdateForm(AppointmentFormValidationMixin, forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ("appointment_date", "reason")
