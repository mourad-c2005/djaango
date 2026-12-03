from datetime import timedelta

from django.contrib import admin
from django.utils import timezone

from AppointmentApp.models import Appointment


class DateRangeFilter(admin.SimpleListFilter):
	title = "date du rendez-vous"
	parameter_name = "date_range"

	def lookups(self, request, model_admin):
		return (
			("today", "Aujourd'hui"),
			("week", "Cette semaine"),
			("upcoming", "À venir"),
		)

	def queryset(self, request, queryset):
		value = self.value()
		now = timezone.now()
		today = timezone.localdate()

		if value == "today":
			return queryset.filter(appointment_date__date=today)
		if value == "week":
			week_start = today - timedelta(days=today.weekday())
			week_end = week_start + timedelta(days=7)
			return queryset.filter(appointment_date__date__gte=week_start, appointment_date__date__lt=week_end)
		if value == "upcoming":
			return queryset.filter(appointment_date__gt=now)
		return queryset


class AppointmentInline(admin.StackedInline):
	model = Appointment
	extra = 0
	fields = ("doctor", "appointment_date", "duration_minutes", "status", "reason", "prescription")
	show_change_link = True


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
	list_display = ("appointment_date", "doctor", "patient", "duration_minutes", "status")
	list_filter = ("status", "doctor", DateRangeFilter)
	search_fields = (
		"patient__last_name",
		"patient__national_id",
		"doctor__last_name",
		"doctor__license_number",
	)
	ordering = ("-appointment_date",)
	readonly_fields = ("created_at", "updated_at")
	fieldsets = (
		("Participants", {"fields": ("doctor", "patient")}),
		("Planification", {"fields": ("appointment_date", "duration_minutes", "status")}),
		("Dossier", {"fields": ("reason", "prescription")}),
		("Suivi", {"fields": ("created_at", "updated_at")}),
	)

	@admin.action(description="Confirmer les rendez-vous sélectionnés")
	def confirm_selected(self, request, queryset):
		queryset.update(status=Appointment.Status.CONFIRMED)

	@admin.action(description="Annuler les rendez-vous sélectionnés")
	def cancel_selected(self, request, queryset):
		queryset.update(status=Appointment.Status.CANCELLED)

	actions = ["confirm_selected", "cancel_selected"]
