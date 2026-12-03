from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from AccountApp.models import Doctor, Patient, Specialty
from AppointmentApp.models import Appointment


class ReadOnlyApiTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.user = user_model.objects.create_user(
            username="api-user",
            password="test-password",
        )
        self.client = APIClient()
        self.client.force_authenticate(self.user)
        self.specialty = Specialty.objects.create(name="Cardiologie")
        self.doctor = Doctor.objects.create(
            username="doctor",
            license_number="123456",
            phone="12345678",
        )
        self.doctor.specialties.add(self.specialty)
        self.patient = Patient.objects.create(
            username="patient",
            national_id="12345678",
            phone="87654321",
            birth_date=timezone.localdate() - timedelta(days=365 * 20),
        )
        self.appointment = Appointment.objects.create(
            doctor=self.doctor,
            patient=self.patient,
            appointment_date=timezone.now() + timedelta(days=1),
            reason="Consultation",
        )

    def test_four_resources_are_readable_by_authenticated_users(self):
        for path in (
            "/api/specialties/",
            "/api/doctors/",
            "/api/patients/",
            "/api/appointments/",
        ):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)

    def test_api_does_not_allow_writes(self):
        response = self.client.post(
            "/api/appointments/",
            {"reason": "A new appointment"},
            format="json",
        )
        self.assertEqual(response.status_code, 405)
        self.assertEqual(Appointment.objects.count(), 1)

    def test_unauthenticated_requests_are_denied(self):
        self.client.force_authenticate(user=None)
        response = self.client.get("/api/patients/")
        self.assertIn(response.status_code, (401, 403))
