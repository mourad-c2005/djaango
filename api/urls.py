from rest_framework.routers import DefaultRouter

from api.views import (
    AppointmentViewSet,
    DoctorViewSet,
    PatientViewSet,
    SpecialtyViewSet,
)

router = DefaultRouter()
router.register("specialties", SpecialtyViewSet, basename="specialty")
router.register("doctors", DoctorViewSet, basename="doctor")
router.register("patients", PatientViewSet, basename="patient")
router.register("appointments", AppointmentViewSet, basename="appointment")

urlpatterns = router.urls
