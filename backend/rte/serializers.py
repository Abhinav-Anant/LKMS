from django.utils import timezone
from rest_framework import serializers

from .models import RteClaim, RteRate, RteSeat


class SeatSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.full_name", read_only=True)
    admission_number = serializers.CharField(source="student.admission_number", read_only=True)
    entry_session_name = serializers.CharField(source="entry_session.name", read_only=True)
    entry_class_name = serializers.CharField(source="entry_class.name", read_only=True)
    is_open = serializers.BooleanField(read_only=True)

    class Meta:
        model = RteSeat
        fields = ["id", "student", "student_name", "admission_number", "entry_session", "entry_session_name",
                  "entry_class", "entry_class_name", "application_reference", "documents_verified_on",
                  "documents_verified_by", "is_open", "ended_on", "end_reason"]
        read_only_fields = ["ended_on", "end_reason"]
        # Re-opening an ended seat is allowed, so the one-per-child check is made by the service.
        extra_kwargs = {"student": {"validators": []}}

    def validate(self, attrs):
        if self.instance and attrs.get("student", self.instance.student) != self.instance.student:
            raise serializers.ValidationError({"student": "A seat cannot be moved to another child."})
        return attrs


class EndSeatSerializer(serializers.Serializer):
    reason = serializers.CharField(max_length=200)
    ended_on = serializers.DateField(required=False)


class RateSerializer(serializers.ModelSerializer):
    class Meta:
        model = RteRate
        fields = ["id", "session", "unit_cost"]
        extra_kwargs = {"session": {"validators": []}}


class ClaimSerializer(serializers.ModelSerializer):
    class Meta:
        model = RteClaim
        fields = ["id", "seat", "session", "instalment", "claimed_amount", "claimed_on", "reference",
                  "received_amount", "received_on", "note"]

    def validate(self, attrs):
        def value(name):
            return attrs.get(name, getattr(self.instance, name, None))

        if self.instance:
            for name in ("seat", "session"):
                if name in attrs and attrs[name] != getattr(self.instance, name):
                    raise serializers.ValidationError({name: "Delete this claim and record a new one instead."})
        if (value("received_amount") is None) != (value("received_on") is None):
            raise serializers.ValidationError({"received_on": "Give both the amount received and the date."})
        for name in ("claimed_on", "received_on"):
            if value(name) and value(name) > timezone.localdate():
                raise serializers.ValidationError({name: "This date is in the future."})

        from .services import session_entitlement

        limit = session_entitlement(value("seat"), value("session"))
        if limit is not None:
            others = RteClaim.objects.filter(seat=value("seat"), session=value("session"))
            if self.instance:
                others = others.exclude(pk=self.instance.pk)
            total = sum((c.claimed_amount for c in others), value("claimed_amount"))
            if total > limit:
                raise serializers.ValidationError(
                    {"claimed_amount": f"The claims for the year would be Rs {total}, more than the Rs {limit} allowed."})
        return attrs
