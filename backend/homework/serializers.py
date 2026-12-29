from django.utils import timezone
from rest_framework import serializers

from academics.models import Section, TeachingAssignment
from academics.scope import sees_all

from .models import Homework


class HomeworkSerializer(serializers.ModelSerializer):
    section = serializers.PrimaryKeyRelatedField(queryset=Section.objects.select_related("session", "school_class"))
    section_label = serializers.SerializerMethodField()
    subject_name = serializers.CharField(source="subject.name", read_only=True, default=None)
    kind_label = serializers.CharField(source="get_kind_display", read_only=True)
    created_by_name = serializers.CharField(source="created_by", read_only=True, default=None)

    class Meta:
        model = Homework
        fields = [
            "id", "section", "section_label", "subject", "subject_name", "kind", "kind_label", "date", "title",
            "body", "due_date", "send_whatsapp", "whatsapp_queued_at", "created_by", "created_by_name",
        ]
        read_only_fields = ["whatsapp_queued_at", "created_by"]

    def get_section_label(self, obj) -> str:
        return f"{obj.section.school_class.name} {obj.section.name}"

    def validate(self, attrs):
        def current(field, default=None):
            return attrs.get(field, getattr(self.instance, field, default))

        section, subject = current("section"), current("subject")
        day, due = current("date") or timezone.localdate(), current("due_date")
        if self.instance and section != self.instance.section:
            raise serializers.ValidationError({"section": "A post cannot be moved to another class."})
        if day > timezone.localdate():
            raise serializers.ValidationError({"date": "The class day cannot be in the future."})
        if not (section.session.start_date <= day <= section.session.end_date):
            raise serializers.ValidationError({"date": "Date is outside this section's session."})
        if due and due < day:
            raise serializers.ValidationError({"due_date": "The due date cannot be before the class day."})
        user = self.context["request"].user
        # The class teacher posts anything for the class; a subject teacher posts for their own subject.
        if not sees_all(user) and section.class_teacher_id != user.pk:
            mine = TeachingAssignment.objects.filter(teacher=user, section=section)
            if subject is None or not mine.filter(subject=subject).exists():
                raise serializers.ValidationError({"subject": "Choose a subject you teach in this class."})
        return attrs


class ParentHomeworkSerializer(serializers.ModelSerializer):
    subject_name = serializers.CharField(source="subject.name", read_only=True, default=None)
    kind_label = serializers.CharField(source="get_kind_display", read_only=True)

    class Meta:
        model = Homework
        fields = ["id", "kind", "kind_label", "subject_name", "date", "title", "body", "due_date"]
