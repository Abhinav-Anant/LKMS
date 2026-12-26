from django.utils.dateparse import parse_date
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework import viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated

from core import audit
from core.permissions import ReadOrManage

from .models import CalendarEntry
from .serializers import CalendarEntrySerializer


def date_param(params, name):
    value = params.get(name)
    if not value:
        return None
    try:
        day = parse_date(value)
    except ValueError:
        day = None
    if day is None:
        raise ValidationError({name: "Use YYYY-MM-DD."})
    return day


@extend_schema_view(list=extend_schema(parameters=[OpenApiParameter("from", str), OpenApiParameter("to", str)]))
class CalendarViewSet(viewsets.ModelViewSet):
    """Holidays and events. All staff read; admin, principal and office change."""

    serializer_class = CalendarEntrySerializer
    permission_classes = [IsAuthenticated, ReadOrManage]
    view_capability = "academics.view"
    manage_capability = "calendar.manage"
    pagination_class = None
    queryset = CalendarEntry.objects.all()

    def get_queryset(self):
        qs = super().get_queryset()
        if self.action != "list":
            return qs
        start, end = date_param(self.request.query_params, "from"), date_param(self.request.query_params, "to")
        if start:
            qs = qs.filter(end_date__gte=start)
        if end:
            qs = qs.filter(start_date__lte=end)
        return qs

    def perform_create(self, serializer):
        audit.record(self.request, "calendar.created", serializer.save(created_by=self.request.user))

    def perform_update(self, serializer):
        audit.record(self.request, "calendar.updated", serializer.save())

    def perform_destroy(self, instance):
        audit.record(self.request, "calendar.deleted", instance)
        instance.delete()
