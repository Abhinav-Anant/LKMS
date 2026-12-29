from django.contrib import admin

from .models import RteClaim, RteRate, RteSeat

admin.site.register(RteRate)


class ReadOnly(admin.ModelAdmin):
    """Seats and claims are changed in the staff app, which keeps the student's RTE mark in step."""

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


admin.site.register(RteSeat, ReadOnly)
admin.site.register(RteClaim, ReadOnly)
