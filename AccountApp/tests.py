from datetime import date

from django.core.exceptions import ValidationError
from django.test import TestCase

from AccountApp.models import Patient


class PatientValidationTests(TestCase):
    def test_birth_date_must_be_in_the_past(self):
        patient = Patient(
            username="patient",
            national_id="12345678",
            phone="12345678",
            birth_date=date.today(),
        )

        with self.assertRaises(ValidationError):
            patient.full_clean()
