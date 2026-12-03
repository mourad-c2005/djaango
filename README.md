# Gestion du cabinet médical

Application Python 3.12 / Django 5.2 de gestion des médecins, patients, spécialités
et rendez-vous.

## Installation et lancement

```powershell
python -m venv env
.\env\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Le tableau de bord se trouve sur `/admin/`. Les pages Front-Office sont accessibles
depuis `/medecins/`, `/patients/` et `/rdv/`.

Pour charger les données d’exemple, exécuter `python scripts/seed_case_study.py`.
Les comptes de démonstration créés par ce script utilisent des mots de passe
temporaires : les remplacer avant toute utilisation réelle.

## API en lecture seule

L’API REST nécessite une authentification Django et expose les listes et détails :

- `/api/specialties/`
- `/api/doctors/`
- `/api/patients/`
- `/api/appointments/`

Les méthodes d’écriture ne sont pas activées.