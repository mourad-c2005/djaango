from datetime import timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from AccountApp.models import Doctor, Patient
from AppointmentApp.models import Appointment


class AppointmentValidationTests(TestCase):
    def setUp(self):
        self.doctor = Doctor.objects.create(
            username="doctor",
            license_number="123456",
            phone="12345678",
        )
        self.patient = Patient.objects.create(
            username="patient",
            national_id="12345678",
            phone="87654321",
            birth_date=timezone.localdate() - timedelta(days=365 * 20),
        )

    def test_new_appointment_must_be_in_the_future(self):
        appointment = Appointment(
            doctor=self.doctor,
            patient=self.patient,
            appointment_date=timezone.now() - timedelta(minutes=1),
            reason="Consultation",
        )

        with self.assertRaises(ValidationError):
            appointment.full_clean()

    def test_past_appointment_can_be_edited_without_changing_its_date(self):
        appointment = Appointment.objects.create(
            doctor=self.doctor,
            patient=self.patient,
            appointment_date=timezone.now() + timedelta(days=1),
            reason="Consultation",
        )
        past_date = timezone.now() - timedelta(days=1)
        Appointment.objects.filter(pk=appointment.pk).update(
            appointment_date=past_date
        )
        appointment.refresh_from_db()
        appointment.reason = "Ordonnance ajoutée"

        appointment.full_clean()

    def test_patient_can_only_see_their_own_appointments(self):
        appointment = Appointment.objects.create(
            doctor=self.doctor,
            patient=self.patient,
            appointment_date=timezone.now() + timedelta(days=1),
            reason="Consultation",
        )
        response = self.client.get(
            reverse("detail_rdv_patient", args=(self.patient.pk, appointment.pk))
        )
        self.assertEqual(response.status_code, 200)

        other_patient = Patient.objects.create(
            username="other",
            national_id="87654321",
            phone="11112222",
            birth_date=timezone.localdate() - timedelta(days=365 * 25),
        )
        response = self.client.get(
            reverse("detail_rdv_patient", args=(other_patient.pk, appointment.pk))
        )
        self.assertEqual(response.status_code, 404)

    def test_status_route_rejects_unknown_status(self):
        response = self.client.get("/rdv/rendez-vous/inconnu/")
        self.assertEqual(response.status_code, 404)

    def test_create_view_uses_patient_from_url_and_pending_status(self):
        appointment_date = timezone.localtime(
            timezone.now() + timedelta(days=2)
        ).strftime("%Y-%m-%d %H:%M:%S")
        response = self.client.post(
            reverse("prendre_rdv", args=(self.patient.pk,)),
            {
                "doctor": self.doctor.pk,
                "appointment_date": appointment_date,
                "reason": "Consultation",
            },
        )

        self.assertEqual(response.status_code, 302)
        appointment = Appointment.objects.get()
        self.assertEqual(appointment.patient, self.patient)
        self.assertEqual(appointment.status, Appointment.Status.PENDING)

    def test_booking_rejects_a_doctor_date_conflict(self):
        appointment_date = timezone.localtime(
            timezone.now() + timedelta(days=2)
        ).replace(microsecond=0)
        Appointment.objects.create(
            doctor=self.doctor,
            patient=self.patient,
            appointment_date=appointment_date,
            reason="Consultation",
        )

        response = self.client.post(
            reverse("prendre_rdv", args=(self.patient.pk,)),
            {
                "doctor": self.doctor.pk,
                "appointment_date": appointment_date.strftime("%Y-%m-%d %H:%M:%S"),
                "reason": "Deuxième consultation",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Appointment.objects.count(), 1)

    def test_front_office_pages_render(self):
        appointment = Appointment.objects.create(
            doctor=self.doctor,
            patient=self.patient,
            appointment_date=timezone.now() + timedelta(days=1),
            reason="Consultation",
        )
        paths = (
            reverse("liste_medecins"),
            reverse("detail_medecin", args=(self.doctor.pk,)),
            reverse("liste_patients"),
            reverse("liste_rdv"),
            reverse("detail_rdv", args=(appointment.pk,)),
            reverse("mes_rdv", args=(self.patient.pk,)),
            reverse("prendre_rdv", args=(self.patient.pk,)),
            reverse("update_rdv", args=(self.patient.pk, appointment.pk)),
        )
        for path in paths:
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)

    def test_patient_can_cancel_an_appointment_using_post(self):
        appointment = Appointment.objects.create(
            doctor=self.doctor,
            patient=self.patient,
            appointment_date=timezone.now() + timedelta(days=1),
            reason="Consultation",
        )
        url = reverse("annuler_rdv", args=(self.patient.pk, appointment.pk))

        self.assertEqual(self.client.get(url).status_code, 405)
        response = self.client.post(url)

        self.assertEqual(response.status_code, 302)
        appointment.refresh_from_db()
        self.assertEqual(appointment.status, Appointment.Status.CANCELLED)

    def test_patient_can_update_pending_appointment_without_changing_status(self):
        appointment = Appointment.objects.create(
            doctor=self.doctor,
            patient=self.patient,
            appointment_date=timezone.now() + timedelta(days=1),
            reason="Consultation",
        )
        appointment_date = timezone.localtime(
            timezone.now() + timedelta(days=3)
        ).strftime("%Y-%m-%d %H:%M:%S")
        response = self.client.post(
            reverse("update_rdv", args=(self.patient.pk, appointment.pk)),
            {"appointment_date": appointment_date, "reason": "Suivi"},
        )

        self.assertEqual(response.status_code, 302)
        appointment.refresh_from_db()
        self.assertEqual(appointment.reason, "Suivi")
        self.assertEqual(appointment.status, Appointment.Status.PENDING)

    def test_delete_view_requires_confirmation_then_redirects_to_patients(self):
        appointment = Appointment.objects.create(
            doctor=self.doctor,
            patient=self.patient,
            appointment_date=timezone.now() + timedelta(days=1),
            reason="Consultation",
        )
        url = reverse("delete_rdv", args=(self.patient.pk, appointment.pk))

        self.assertEqual(self.client.get(url).status_code, 200)
        response = self.client.post(url)

        self.assertRedirects(response, reverse("liste_patients"))
        self.assertFalse(Appointment.objects.filter(pk=appointment.pk).exists())
