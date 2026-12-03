from django.urls import path, re_path

from AppointmentApp import views

urlpatterns = [
    path("", views.ListRendezVous.as_view(), name="liste_rdv"),
    re_path(
        r"^rendez-vous/(?P<status>en-attente|confirme|annule)/$",
        views.rendez_vous_par_statut,
        name="rendez_vous_par_statut",
    ),
    path("detail/<int:pk>/", views.DetailRendezVous.as_view(), name="detail_rdv"),
    path("patients/<int:patient_id>/", views.MesRdv, name="mes_rdv"),
    path(
        "patients/<int:patient_id>/rendez-vous/<int:rdv_id>/",
        views.DetailRdv,
        name="detail_rdv_patient",
    ),
    path(
        "patients/<int:patient_id>/rendez-vous/<int:pk>/modifier/",
        views.UpdateRdv.as_view(),
        name="update_rdv",
    ),
    path(
        "patients/<int:patient_id>/rendez-vous/<int:rdv_id>/annuler/",
        views.AnnulerRdv,
        name="annuler_rdv",
    ),
    path(
        "patients/<int:patient_id>/rendez-vous/<int:pk>/supprimer/",
        views.DeleteRdv.as_view(),
        name="delete_rdv",
    ),
    path(
        "patients/<int:patient_id>/nouveau/",
        views.PrendreRdv.as_view(),
        name="prendre_rdv",
    ),
]
