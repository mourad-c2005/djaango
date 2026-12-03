from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ReadOnlyModelViewSet

from AccountApp.models import Doctor, Patient, Specialty
from AppointmentApp.models import Appointment
from api.serializers import (
    AppointmentSerializer,
    DoctorSerializer,
    PatientSerializer,
    SpecialtySerializer,
)


class SpecialtyViewSet(ReadOnlyModelViewSet):
    queryset = Specialty.objects.all()
    serializer_class = SpecialtySerializer
    permission_classes = (IsAuthenticated,)


class DoctorViewSet(ReadOnlyModelViewSet):
    queryset = Doctor.objects.prefetch_related("specialties").order_by("username")
    serializer_class = DoctorSerializer
    permission_classes = (IsAuthenticated,)


class PatientViewSet(ReadOnlyModelViewSet):
    queryset = Patient.objects.all().order_by("username")
    serializer_class = PatientSerializer
    permission_classes = (IsAuthenticated,)


class AppointmentViewSet(ReadOnlyModelViewSet):
    queryset = Appointment.objects.select_related("doctor", "patient")
    serializer_class = AppointmentSerializer
    permission_classes = (IsAuthenticated,)
