from django.urls import path
from django.views.generic import RedirectView

from AccountApp import views

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="liste_medecins", permanent=False)),
    path("bonjour/<str:classe>/", views.bonjour, name="bonjour"),
    path("medecins/", views.ListMedecin.as_view(), name="liste_medecins"),
    path("medecins/<int:pk>/", views.DetailMedecin, name="detail_medecin"),
    path("patients/", views.ListPatient.as_view(), name="liste_patients"),
]
