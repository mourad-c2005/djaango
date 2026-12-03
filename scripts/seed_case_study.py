from datetime import timedelta
import os
import sys
from pathlib import Path

import django

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "GestionCabinetMedical.settings")
django.setup()

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.utils import timezone

from AccountApp.models import Doctor, Patient, Specialty  # noqa: E402
from AppointmentApp.models import Appointment  # noqa: E402


User = get_user_model()


specialty_names = [
    "Cardiologie",
    "Dermatologie",
    "Pediatrie",
    "Neurologie",
    "Orthopedie",
]
specialties = {}
for name in specialty_names:
    obj, _ = Specialty.objects.get_or_create(name=name)
    specialties[name] = obj


doctor_data = [
    {
        "username": "drahmed",
        "first_name": "Ahmed",
        "last_name": "Ben Ali",
        "email": "dr.ahmed@example.com",
        "license_number": "123456",
        "phone": "11112222",
        "specialties": ["Cardiologie"],
    },
    {
        "username": "drsami",
        "first_name": "Sami",
        "last_name": "Mansour",
        "email": "dr.sami@example.com",
        "license_number": "223344",
        "phone": "22223333",
        "specialties": ["Dermatologie"],
    },
    {
        "username": "drnour",
        "first_name": "Nour",
        "last_name": "Trabelsi",
        "email": "dr.nour@example.com",
        "license_number": "334455",
        "phone": "33334444",
        "specialties": ["Pediatrie"],
    },
    {
        "username": "drmouna",
        "first_name": "Mouna",
        "last_name": "Jlassi",
        "email": "dr.mouna@example.com",
        "license_number": "445566",
        "phone": "44445555",
        "specialties": ["Neurologie"],
    },
    {
        "username": "dryassine",
        "first_name": "Yassine",
        "last_name": "Khadhraoui",
        "email": "dr.yassine@example.com",
        "license_number": "556677",
        "phone": "55556666",
        "specialties": ["Orthopedie", "Cardiologie"],
    },
]

doctors = []
for d in doctor_data:
    obj = Doctor.objects.filter(username=d["username"]).first()
    if obj is None:
        obj = Doctor(username=d["username"])
    obj.first_name = d["first_name"]
    obj.last_name = d["last_name"]
    obj.email = d["email"]
    obj.license_number = d["license_number"]
    obj.phone = d["phone"]
    obj.is_staff = True
    obj.set_password("TempDoc2026!")
    obj.save()
    obj.specialties.set([specialties[name] for name in d["specialties"]])
    doctors.append(obj)


patient_data = [
    {
        "username": "patamel",
        "first_name": "Amel",
        "last_name": "Gharbi",
        "email": "amel@example.com",
        "national_id": "10000001",
        "phone": "66667777",
        "birth_date": "1995-05-10",
    },
    {
        "username": "patines",
        "first_name": "Ines",
        "last_name": "Ben Salem",
        "email": "ines@example.com",
        "national_id": "10000002",
        "phone": "77778888",
        "birth_date": "1992-11-03",
    },
    {
        "username": "patwalid",
        "first_name": "Walid",
        "last_name": "Haddad",
        "email": "walid@example.com",
        "national_id": "10000003",
        "phone": "88889999",
        "birth_date": "1988-07-21",
    },
    {
        "username": "patrim",
        "first_name": "Rim",
        "last_name": "Chaari",
        "email": "rim@example.com",
        "national_id": "10000004",
        "phone": "99990000",
        "birth_date": "2000-02-14",
    },
    {
        "username": "patfiras",
        "first_name": "Firas",
        "last_name": "Brahmi",
        "email": "firas@example.com",
        "national_id": "10000005",
        "phone": "12344321",
        "birth_date": "1990-09-30",
    },
]

patients = []
for p in patient_data:
    obj = Patient.objects.filter(username=p["username"]).first()
    if obj is None:
        obj = Patient(username=p["username"])
    obj.first_name = p["first_name"]
    obj.last_name = p["last_name"]
    obj.email = p["email"]
    obj.national_id = p["national_id"]
    obj.phone = p["phone"]
    obj.birth_date = p["birth_date"]
    obj.set_password("TempPat2026!")
    obj.save()
    patients.append(obj)


base = timezone.now() + timedelta(days=1)
appointment_specs = [
    (0, 0, 0, Appointment.Status.PENDING),
    (1, 1, 2, Appointment.Status.CONFIRMED),
    (2, 2, 4, Appointment.Status.PENDING),
    (3, 3, 6, Appointment.Status.CANCELLED),
    (4, 4, 8, Appointment.Status.PENDING),
    (0, 1, 10, Appointment.Status.CONFIRMED),
    (1, 2, 12, Appointment.Status.PENDING),
    (2, 3, 14, Appointment.Status.CONFIRMED),
    (3, 4, 16, Appointment.Status.PENDING),
    (4, 0, 18, Appointment.Status.CANCELLED),
]

created_count = 0
for i, (d_idx, p_idx, hours_offset, status) in enumerate(appointment_specs, start=1):
    appt_date = base + timedelta(hours=hours_offset)
    _, created = Appointment.objects.get_or_create(
        doctor=doctors[d_idx],
        patient=patients[p_idx],
        appointment_date=appt_date,
        defaults={
            "reason": f"Consultation #{i}",
            "duration_minutes": 30 + (i % 3) * 15,
            "status": status,
        },
    )
    if created:
        created_count += 1


secretaires_group, _ = Group.objects.get_or_create(name="Secrétaires")
secretaires_group.permissions.clear()

perm_targets = [
    (Appointment, ["view_appointment", "add_appointment", "change_appointment"]),
    (Doctor, ["view_doctor"]),
    (Patient, ["view_patient"]),
    (Specialty, ["view_specialty"]),
]

for model, codenames in perm_targets:
    ct = ContentType.objects.get_for_model(model)
    perms = Permission.objects.filter(content_type=ct, codename__in=codenames)
    secretaires_group.permissions.add(*perms)


sec, _ = User.objects.get_or_create(
    username="secretaire1",
    defaults={
        "email": "secretaire1@example.com",
        "first_name": "Secretaire",
        "last_name": "Un",
        "is_staff": True,
        "is_superuser": False,
    },
)
sec.email = "secretaire1@example.com"
sec.first_name = "Secretaire"
sec.last_name = "Un"
sec.is_staff = True
sec.is_superuser = False
sec.set_password("SecretaireTemp2026!")
sec.save()
sec.groups.add(secretaires_group)


if not User.objects.filter(is_superuser=True).exists():
    User.objects.create_superuser(
        username="admin",
        email="admin@example.com",
        password="AdminTemp2026!",
    )


print("DONE")
print("Specialties:", Specialty.objects.count())
print("Doctors:", Doctor.objects.count())
print("Patients:", Patient.objects.count())
print("Appointments:", Appointment.objects.count(), "(created this run:", created_count, ")")
print("Group Secrétaires exists:", Group.objects.filter(name="Secrétaires").exists())
print("User secretaire1 exists:", User.objects.filter(username="secretaire1").exists())
print("Superusers:", User.objects.filter(is_superuser=True).count())
