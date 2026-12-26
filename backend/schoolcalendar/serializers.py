from rest_framework import serializers

from .models import CalendarEntry

MAX_DAYS = 90


class CalendarEntrySerializer(serializers.ModelSerializer):
    kind_label = serializers.CharField(source="get_kind_display", read_only=True)
    end_date = serializers.DateField(required=False)

    class Meta:
        model = CalendarEntry
        fields = ["id", "title", "kind", "kind_label", "start_date", "end_date", "students_only", "description"]

    def validate(self, attrs):
        start = attrs.get("start_date", getattr(self.instance, "start_date", None))
        end = attrs.get("end_date", getattr(self.instance, "end_date", None)) or start
        if end < start:
            raise serializers.ValidationError({"end_date": "The last day cannot be before the first day."})
        if (end - start).days >= MAX_DAYS:
            raise serializers.ValidationError({"end_date": f"One entry can cover at most {MAX_DAYS} days."})
        attrs["end_date"] = end
        return attrs
