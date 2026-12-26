from django.contrib import admin

from .models import CalendarEntry


@admin.register(CalendarEntry)
class CalendarEntryAdmin(admin.ModelAdmin):
    list_display = ["title", "kind", "start_date", "end_date", "students_only"]
    list_filter = ["kind"]
    search_fields = ["title"]
