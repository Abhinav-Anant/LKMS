from rest_framework import serializers

from .models import LeaveRequest, LeaveType, StaffAttendance, StaffMember


class MemberSerializer(serializers.ModelSerializer):
    name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    has_login = serializers.SerializerMethodField()

    class Meta:
        model = StaffMember
        fields = ["id", "name", "job_title", "on_register", "has_login"]

    def get_has_login(self, member) -> bool:
        return member.user_id is not None

    def validate(self, data):
        member = self.instance
        if member and member.user_id:
            data.pop("name", None)  # the login's name is used
        elif not data.get("name", member.name if member else "").strip():
            raise serializers.ValidationError({"name": "Enter a name."})
        return data

    def to_representation(self, member):
        return {**super().to_representation(member), "name": member.display_name, "job_title": member.job_title}


class DateQuerySerializer(serializers.Serializer):
    date = serializers.DateField()


class RegisterRowSerializer(serializers.Serializer):
    staff = serializers.IntegerField()
    status = serializers.ChoiceField(choices=StaffAttendance.Status.choices)
    note = serializers.CharField(max_length=200, required=False, allow_blank=True, default="")


class RegisterMarkSerializer(serializers.Serializer):
    date = serializers.DateField()
    records = RegisterRowSerializer(many=True, allow_empty=False)


class LeaveTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = LeaveType
        fields = ["id", "name", "days_per_year", "is_active"]


class LeaveSerializer(serializers.ModelSerializer):
    staff_name = serializers.CharField(source="staff.display_name", read_only=True)
    leave_type_name = serializers.CharField(source="leave_type.name", read_only=True)
    decided_by_name = serializers.SerializerMethodField()
    days = serializers.FloatField(read_only=True)

    class Meta:
        model = LeaveRequest
        fields = ["id", "staff", "staff_name", "leave_type", "leave_type_name", "start_date", "end_date", "half_day",
                  "days", "reason", "status", "decided_by_name", "decision_note", "created_at"]

    def get_decided_by_name(self, leave) -> str:
        return str(leave.decided_by) if leave.decided_by else ""


class ApplySerializer(serializers.Serializer):
    staff = serializers.PrimaryKeyRelatedField(queryset=StaffMember.objects.all(), required=False)
    leave_type = serializers.PrimaryKeyRelatedField(queryset=LeaveType.objects.filter(is_active=True))
    start_date = serializers.DateField()
    end_date = serializers.DateField()
    half_day = serializers.BooleanField(default=False)
    reason = serializers.CharField(max_length=300)


class DecideSerializer(serializers.Serializer):
    approve = serializers.BooleanField()
    note = serializers.CharField(max_length=200, required=False, allow_blank=True, default="")


class AssignSerializer(serializers.Serializer):
    date = serializers.DateField()
    section = serializers.IntegerField()
    period = serializers.IntegerField()
    substitute = serializers.IntegerField(allow_null=True)
