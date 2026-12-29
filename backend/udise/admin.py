from django.contrib import admin

from .models import ApaarConsent, UdiseProfile


@admin.register(UdiseProfile)
class UdiseProfileAdmin(admin.ModelAdmin):
    list_display = ["student", "pen", "apaar_id"]
    search_fields = ["student__first_name", "student__last_name", "pen"]
    raw_id_fields = ["student"]


@admin.register(ApaarConsent)
class ApaarConsentAdmin(admin.ModelAdmin):
    list_display = ["student", "decision", "signed_by", "signed_on"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
