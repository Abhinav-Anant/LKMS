import calendar
from collections import Counter

from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from attendance.views import parse_month
from core import audit
from core.permissions import Can, ReadOrManage, has_capability
from schoolcalendar.services import is_working_day

from . import serializers, services
from .models import LeaveRequest, LeaveType, StaffAttendance, StaffMember, Substitution


def query_date(request):
    query = serializers.DateQuerySerializer(data={"date": request.query_params.get("date") or timezone.localdate()})
    query.is_valid(raise_exception=True)
    return query.validated_data["date"]


def validated(serializer_class, request):
    data = serializer_class(data=request.data)
    data.is_valid(raise_exception=True)
    return data.validated_data


class MemberViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, mixins.UpdateModelMixin, viewsets.GenericViewSet):
    """Everyone on the staff register, including helpers without a login."""

    serializer_class = serializers.MemberSerializer
    permission_classes = [IsAuthenticated, Can("staff_attendance.manage")]
    pagination_class = None
    filter_backends = []

    def get_queryset(self):
        StaffMember.sync()
        return StaffMember.objects.select_related("user").order_by("-on_register", "user__first_name", "name")

    def perform_create(self, serializer):
        audit.record(self.request, "staff_member.added", serializer.save())

    def perform_update(self, serializer):
        audit.record(self.request, "staff_member.updated", serializer.save())


class RegisterView(APIView):
    """The staff attendance register for one day."""

    permission_classes = [IsAuthenticated, Can("staff_attendance.manage")]

    @extend_schema(parameters=[serializers.DateQuerySerializer], responses=OpenApiTypes.OBJECT)
    def get(self, request):
        return Response(self.register(query_date(request)))

    @extend_schema(request=serializers.RegisterMarkSerializer, responses=OpenApiTypes.OBJECT)
    def post(self, request):
        data = validated(serializers.RegisterMarkSerializer, request)
        services.mark(request, data["date"], data["records"])
        return Response(self.register(data["date"]))

    @staticmethod
    def register(day):
        records = {r.staff_id: r for r in StaffAttendance.objects.filter(date=day)}
        leave = services.approved_leave(day)
        members = StaffMember.current()
        # Someone since removed from the register still shows on the days they were marked.
        extra = set(records) - {m.pk for m in members}
        members += list(StaffMember.objects.filter(pk__in=extra).select_related("user"))
        rows = []
        for m in members:
            record, on_leave = records.get(m.pk), leave.get(m.pk)
            rows.append({
                "staff": m.pk, "name": m.display_name, "job_title": m.title,
                "status": record.status if record else None, "note": record.note if record else "",
                "leave": on_leave.leave_type.name if on_leave else None,
                "suggested": services.leave_status(on_leave) if on_leave else None,
            })
        return {
            "date": day, "marked": bool(records), "rows": rows,
            "can_edit": is_working_day(day, staff=True) and day <= timezone.localdate(),
            "working_day": is_working_day(day, staff=True),
        }


class MonthView(APIView):
    """Attendance totals per staff member for one month."""

    permission_classes = [IsAuthenticated, Can("staff_attendance.manage")]

    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request):
        start = parse_month(request.query_params.get("month"))
        end = start.replace(day=calendar.monthrange(start.year, start.month)[1])
        counts = {}
        for staff_id, status in StaffAttendance.objects.filter(date__range=(start, end)).values_list("staff_id", "status"):
            counts.setdefault(staff_id, Counter())[status] += 1
        current = {m.pk for m in StaffMember.current()}
        members = StaffMember.objects.filter(pk__in=current | set(counts)).select_related("user")
        rows = []
        for m in sorted(members, key=lambda m: m.display_name.lower()):
            c = counts.get(m.pk, Counter())
            rows.append({
                "staff": m.pk, "name": m.display_name, "job_title": m.title,
                **{s: c[s] for s in StaffAttendance.Status.values},
                "marked_days": sum(c.values()),
                "days_worked": c["present"] + c["late"] + c["half_day"] / 2,
            })
        return Response(rows)


class LeaveTypeViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, mixins.UpdateModelMixin, viewsets.GenericViewSet):
    queryset = LeaveType.objects.all()
    serializer_class = serializers.LeaveTypeSerializer
    permission_classes = [IsAuthenticated, ReadOrManage]
    view_capability = "leave.apply"
    manage_capability = "leave.approve"
    pagination_class = None
    filter_backends = []


class LeaveViewSet(viewsets.GenericViewSet):
    """Leave requests. Staff see their own; the principal and admin see and decide everyone's."""

    serializer_class = serializers.LeaveSerializer
    permission_classes = [IsAuthenticated, Can("leave.apply")]
    pagination_class = None
    filter_backends = []

    def get_queryset(self):
        qs = LeaveRequest.objects.select_related("staff__user", "leave_type", "decided_by")
        if has_capability(self.request.user, "leave.approve"):
            return qs
        return qs.filter(staff__user=self.request.user)

    def list(self, request):
        qs = self.get_queryset()
        if request.query_params.get("all") != "1":
            qs = qs.filter(staff__user=request.user)
        if request.query_params.get("status"):
            qs = qs.filter(status=request.query_params["status"])
        return Response(self.get_serializer(qs[:200], many=True).data)

    @extend_schema(request=serializers.ApplySerializer, responses={201: serializers.LeaveSerializer})
    def create(self, request):
        data = validated(serializers.ApplySerializer, request)
        own = StaffMember.for_user(request.user)
        member = data.pop("staff", None) or own
        if member != own and not has_capability(request.user, "leave.approve"):
            raise PermissionDenied("You can only apply for your own leave.")
        leave = services.apply_for_leave(request, member, **data)
        return Response(self.get_serializer(leave).data, status=201)

    @extend_schema(request=serializers.DecideSerializer)
    @action(detail=True, methods=["post"])
    def decide(self, request, pk=None):
        if not has_capability(request.user, "leave.approve"):
            raise PermissionDenied("Only the principal or admin can decide leave.")
        data = validated(serializers.DecideSerializer, request)
        leave = services.decide(request, self.get_object(), data["approve"], data["note"])
        return Response(self.get_serializer(leave).data)

    @extend_schema(request=None)
    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        leave = services.cancel(request, self.get_object())
        return Response(self.get_serializer(leave).data)

    @extend_schema(responses=OpenApiTypes.OBJECT)
    @action(detail=False)
    def balances(self, request):
        member = StaffMember.for_user(request.user)
        staff = request.query_params.get("staff")
        if staff and staff != str(member.pk):
            if not has_capability(request.user, "leave.approve") or not staff.isdigit():
                raise PermissionDenied("You can only see your own balance.")
            member = StaffMember.objects.filter(pk=staff).first() or member
        return Response(services.balances(member, services.session_for(timezone.localdate())))


class SubstituteView(APIView):
    """Periods of absent teachers on a date, and who covers them."""

    permission_classes = [IsAuthenticated, Can("substitutes.manage")]

    @extend_schema(parameters=[serializers.DateQuerySerializer], responses=OpenApiTypes.OBJECT)
    def get(self, request):
        day = query_date(request)
        return Response({"date": day, "working_day": is_working_day(day), "rows": services.substitution_board(day)})

    @extend_schema(request=serializers.AssignSerializer, responses=OpenApiTypes.OBJECT)
    def post(self, request):
        data = validated(serializers.AssignSerializer, request)
        services.assign(request, data["date"], data["section"], data["period"], data["substitute"])
        day = data["date"]
        return Response({"date": day, "working_day": is_working_day(day), "rows": services.substitution_board(day)})


class MyCoversView(APIView):
    """The periods the signed-in teacher is covering on a date (today by default)."""

    permission_classes = [IsAuthenticated, Can("leave.apply")]

    @extend_schema(parameters=[serializers.DateQuerySerializer], responses=OpenApiTypes.OBJECT)
    def get(self, request):
        day = query_date(request)
        covers = Substitution.objects.filter(date=day, substitute__user=request.user).select_related(
            "section__school_class", "period", "subject", "absent__user"
        )
        return Response([{
            "id": c.pk, "section": c.section_id, "section_label": f"{c.section.school_class.name} {c.section.name}",
            "period_number": c.period.number, "start_time": c.period.start_time, "subject": c.subject.name,
            "absent_name": c.absent.display_name,
            "takes_attendance": services.stands_in_for_class_teacher(request.user, c.section, day),
        } for c in covers])
