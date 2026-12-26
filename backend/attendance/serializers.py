from rest_framework import serializers

from . import leave
from .models import AttendanceRecord, LeaveRequest


class SheetQuerySerializer(serializers.Serializer):
    section = serializers.IntegerField()
    date = serializers.DateField()


class SheetRowSerializer(serializers.Serializer):
    student = serializers.IntegerField()
    roll_number = serializers.IntegerField(allow_null=True)
    name = serializers.CharField()
    admission_number = serializers.CharField()
    status = serializers.ChoiceField(choices=AttendanceRecord.Status.choices, allow_null=True)
    note = serializers.CharField(allow_blank=True)
    on_approved_leave = serializers.BooleanField()


class SheetSerializer(serializers.Serializer):
    section = serializers.IntegerField()
    section_label = serializers.CharField()
    date = serializers.DateField()
    can_edit = serializers.BooleanField()
    marked = serializers.BooleanField()
    marked_by = serializers.CharField(allow_null=True)
    rows = SheetRowSerializer(many=True)


class AttendanceRowSerializer(serializers.Serializer):
    student = serializers.IntegerField()
    status = serializers.ChoiceField(choices=AttendanceRecord.Status.choices)
    note = serializers.CharField(max_length=200, required=False, allow_blank=True, default="")


class AttendanceMarkSerializer(serializers.Serializer):
    section = serializers.IntegerField()
    date = serializers.DateField()
    records = AttendanceRowSerializer(many=True, allow_empty=False)


class MonthSummaryRowSerializer(serializers.Serializer):
    student = serializers.IntegerField()
    roll_number = serializers.IntegerField(allow_null=True)
    name = serializers.CharField()
    present = serializers.IntegerField()
    absent = serializers.IntegerField()
    late = serializers.IntegerField()
    leave = serializers.IntegerField()
    marked_days = serializers.IntegerField()
    percentage = serializers.FloatField(allow_null=True)


class LeaveRequestSerializer(serializers.ModelSerializer):
    """A leave request as the parent sees it."""

    status_label = serializers.CharField(source="get_status_display", read_only=True)

    class Meta:
        model = LeaveRequest
        fields = ["id", "start_date", "end_date", "reason", "status", "status_label", "decision_note", "created_at"]
        read_only_fields = ["status", "decision_note", "created_at"]


class StaffLeaveRequestSerializer(LeaveRequestSerializer):
    student_name = serializers.CharField(source="student.full_name", read_only=True)
    class_label = serializers.SerializerMethodField()
    decided_by_name = serializers.CharField(source="decided_by", read_only=True, default=None)
    can_decide = serializers.SerializerMethodField()

    class Meta(LeaveRequestSerializer.Meta):
        fields = LeaveRequestSerializer.Meta.fields + [
            "student", "student_name", "class_label", "decided_by_name", "can_decide",
        ]

    def _enrollment(self, obj):
        if not hasattr(obj, "_enrollment"):
            obj._enrollment = leave.enrollment_of(obj)
        return obj._enrollment

    def get_class_label(self, obj) -> str | None:
        e = self._enrollment(obj)
        return f"{e.section.school_class.name} {e.section.name}" if e else None

    def get_can_decide(self, obj) -> bool:
        return obj.status == LeaveRequest.Status.PENDING and leave.can_decide(
            self.context["request"].user, self._enrollment(obj))


class LeaveDecisionSerializer(serializers.Serializer):
    decision = serializers.ChoiceField(choices=["approved", "rejected"])
    note = serializers.CharField(max_length=200, required=False, allow_blank=True, default="")
