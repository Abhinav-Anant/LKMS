from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from academics.models import AcademicSession
from core import audit, sheets
from core.permissions import Can, ReadOrManage

from . import services
from .models import RteClaim, RteRate, RteSeat
from .serializers import ClaimSerializer, EndSeatSerializer, RateSerializer, SeatSerializer


class _Base:
    permission_classes = [IsAuthenticated, ReadOrManage]
    view_capability = "rte.view"
    manage_capability = "rte.manage"


class SeatViewSet(_Base, mixins.CreateModelMixin, mixins.ListModelMixin, mixins.RetrieveModelMixin,
                  mixins.UpdateModelMixin, viewsets.GenericViewSet):
    """Children on RTE seats. Seats are ended, never deleted."""

    serializer_class = SeatSerializer
    queryset = RteSeat.objects.select_related("student", "entry_session", "entry_class")
    filterset_fields = ["student"]

    def create(self, request, *args, **kwargs):
        data = self.get_serializer(data=request.data)
        data.is_valid(raise_exception=True)
        details = dict(data.validated_data)
        try:
            seat = services.open_seat(request, details.pop("student"), **details)
        except ValueError as error:
            raise ValidationError({"student": [str(error)]}) from error
        return Response(self.get_serializer(seat).data, status=201)

    def perform_update(self, serializer):
        audit.record(self.request, "rte.seat_updated", serializer.save())

    @extend_schema(request=EndSeatSerializer, responses=SeatSerializer)
    @action(detail=True, methods=["post"])
    def end(self, request, pk=None):
        data = EndSeatSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        try:
            seat = services.end_seat(request, self.get_object(), **data.validated_data)
        except ValueError as error:
            raise ValidationError(str(error)) from error
        return Response(self.get_serializer(seat).data)


class ClaimViewSet(_Base, mixins.CreateModelMixin, mixins.ListModelMixin, mixins.UpdateModelMixin,
                   mixins.DestroyModelMixin, viewsets.GenericViewSet):
    serializer_class = ClaimSerializer
    queryset = RteClaim.objects.select_related("seat__student", "session")
    filterset_fields = ["seat", "session"]

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        self._lock_seat(request.data.get("seat"))
        return super().create(request, *args, **kwargs)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        self._lock_seat(self.get_object().seat_id)
        return super().update(request, *args, **kwargs)

    def _lock_seat(self, seat_id):
        """Two claims saved at once must not both fit under the year's limit."""
        if str(seat_id).isdigit():
            list(RteSeat.objects.select_for_update().filter(pk=seat_id))

    def perform_create(self, serializer):
        claim = serializer.save(recorded_by=self.request.user)
        audit.record(self.request, "rte.claim_recorded", claim, amount=str(claim.claimed_amount))

    def perform_update(self, serializer):
        claim = serializer.save()
        audit.record(self.request, "rte.claim_updated", claim, amount=str(claim.claimed_amount),
                     received=str(claim.received_amount))

    def perform_destroy(self, instance):
        if instance.received_amount is not None:
            raise ValidationError("Money has been recorded against this claim, so it cannot be deleted.")
        audit.record(self.request, "rte.claim_deleted", instance, amount=str(instance.claimed_amount))
        instance.delete()


class RateView(APIView):
    """Set the state's per-child amount for a session."""

    permission_classes = [IsAuthenticated, Can("rte.manage")]

    @extend_schema(request=RateSerializer, responses=RateSerializer)
    def put(self, request):
        data = RateSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        rate, _ = RteRate.objects.update_or_create(
            session=data.validated_data["session"], defaults={"unit_cost": data.validated_data["unit_cost"]})
        audit.record(request, "rte.rate_set", rate, unit_cost=str(rate.unit_cost))
        return Response(RateSerializer(rate).data)


def _session(request):
    pk = request.query_params.get("session")
    if pk:
        if not pk.isdigit():
            raise ValidationError({"session": "Choose a session."})
        return get_object_or_404(AcademicSession, pk=pk)
    session = AcademicSession.current()
    if session is None:
        raise ValidationError({"session": "No current session is set."})
    return session


def _money(value):
    return None if value is None else f"{value:.2f}"  # the same on every database


class SummaryView(APIView):
    """The year's RTE children with entitlement, claims, money received and attendance."""

    permission_classes = [IsAuthenticated, Can("rte.view")]

    def get(self, request):
        session = _session(request)
        rate, rows = services.report(session)
        return Response({
            "session": session.pk, "session_name": session.name, "unit_cost": _money(rate.unit_cost if rate else None),
            "rows": [{
                **SeatSerializer(r["seat"]).data,
                **{k: r[k] for k in ("class_label", "days_present", "days_marked", "past_last_free_class")},
                **{k: _money(r[k]) for k in ("class_fee", "entitlement", "claimed", "received", "unpaid_invoices")},
                "claims": ClaimSerializer(r["claims"], many=True).data,
            } for r in rows],
        })


class ExportView(APIView):
    """The year's claim list as a spreadsheet, to check against the RTE portal."""

    permission_classes = [IsAuthenticated, Can("rte.view")]

    def get(self, request):
        session = _session(request)
        rate, rows = services.report(session)
        headings = ["Admission no.", "Name", "Father", "Date of birth", "Class", "RTE application no.",
                    "Entry session", "Entry class", "Days present", "Days marked", "School fee for the year",
                    "Amount claimable", "Claimed", "Received", "Seat ended"]
        table = []
        for r in rows:
            seat, student = r["seat"], r["seat"].student
            father = student.guardian_links.filter(relationship="father").select_related("guardian").first()
            table.append([
                student.admission_number, student.full_name, father.guardian.full_name if father else "",
                student.date_of_birth.strftime("%d/%m/%Y"), r["class_label"], seat.application_reference,
                seat.entry_session.name, seat.entry_class.name, r["days_present"], r["days_marked"], r["class_fee"],
                r["entitlement"], r["claimed"], r["received"],
                seat.ended_on.strftime("%d/%m/%Y") if seat.ended_on else "",
            ])
        audit.record(request, "rte.exported", session, children=len(table), date=str(timezone.localdate()))
        return sheets.download(sheets.workbook(("RTE claims", headings, table)), f"rte-{session.name}.xlsx")
