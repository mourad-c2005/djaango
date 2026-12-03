from rest_framework import serializers

from AccountApp.models import Doctor, Patient, Specialty
from AppointmentApp.models import Appointment


class SpecialtySerializer(serializers.ModelSerializer):
    class Meta:
        model = Specialty
        fields = ("id", "name")


class DoctorSerializer(serializers.ModelSerializer):
    specialties = serializers.StringRelatedField(many=True, read_only=True)

    class Meta:
        model = Doctor
        fields = (
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "license_number",
            "phone",
            "specialties",
        )


class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = (
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "national_id",
            "phone",
            "birth_date",
        )


class AppointmentSerializer(serializers.ModelSerializer):
    status_label = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = Appointment
        fields = (
            "id",
            "doctor",
            "patient",
            "appointment_date",
            "duration_minutes",
            "reason",
            "prescription",
            "status",
            "status_label",
            "created_at",
            "updated_at",
        )
