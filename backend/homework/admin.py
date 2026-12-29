from django.contrib import admin

from .models import Homework


@admin.register(Homework)
class HomeworkAdmin(admin.ModelAdmin):
    list_display = ["title", "section", "subject", "kind", "date"]
    list_filter = ["kind", "section__session"]
    search_fields = ["title"]
