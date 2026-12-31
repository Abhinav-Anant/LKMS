from django.utils import timezone
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from academics.models import Section, TeachingAssignment
from academics.scope import sees_all
from core.storage import validate_upload

from .models import Homework, HomeworkAttachment, HomeworkMessage, HomeworkRecord


class AttachmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = HomeworkAttachment
        fields = ["id", "name", "content_type"]


class AttachmentUploadSerializer(serializers.Serializer):
    file = serializers.FileField()

    def validate(self, attrs):
        upload = attrs["file"]
        name = upload.name[-100:]  # validate_upload renames the file
        try:
            _, content_type, _ = validate_upload(upload)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"file": exc.messages}) from exc
        return {"file": upload, "name": name, "content_type": content_type}


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = HomeworkMessage
        fields = ["id", "from_parent", "text", "created_at"]


class RegisterEntrySerializer(serializers.Serializer):
    student = serializers.IntegerField()
    name = serializers.CharField(read_only=True)
    roll_number = serializers.IntegerField(read_only=True, allow_null=True)
    status = serializers.ChoiceField(choices=HomeworkRecord.Status.choices, allow_blank=True, required=False)
    comment = serializers.CharField(max_length=500, allow_blank=True, required=False)
    seen_at = serializers.DateTimeField(read_only=True, allow_null=True)
    awaiting_reply = serializers.BooleanField(read_only=True)
    messages = MessageSerializer(many=True, read_only=True)


class RegisterSerializer(serializers.Serializer):
    students = RegisterEntrySerializer(many=True, allow_empty=False, max_length=200)


class ReplySerializer(serializers.Serializer):
    student = serializers.IntegerField()
    text = serializers.CharField(max_length=500)


class HomeworkSerializer(serializers.ModelSerializer):
    section = serializers.PrimaryKeyRelatedField(queryset=Section.objects.select_related("session", "school_class"))
    section_label = serializers.SerializerMethodField()
    subject_name = serializers.CharField(source="subject.name", read_only=True, default=None)
    kind_label = serializers.CharField(source="get_kind_display", read_only=True)
    created_by_name = serializers.CharField(source="created_by", read_only=True, default=None)
    attachments = AttachmentSerializer(many=True, read_only=True)
    done_count = serializers.IntegerField(read_only=True, default=0)
    incomplete_count = serializers.IntegerField(read_only=True, default=0)
    not_done_count = serializers.IntegerField(read_only=True, default=0)
    seen_count = serializers.IntegerField(read_only=True, default=0)
    question_count = serializers.IntegerField(read_only=True, default=0)
    can_mark = serializers.SerializerMethodField()

    class Meta:
        model = Homework
        fields = [
            "id", "section", "section_label", "subject", "subject_name", "kind", "kind_label", "date", "title",
            "body", "due_date", "send_whatsapp", "whatsapp_queued_at", "created_by", "created_by_name", "attachments", "done_count",
            "incomplete_count", "not_done_count", "seen_count", "question_count", "can_mark",
        ]
        read_only_fields = ["whatsapp_queued_at", "created_by"]

    def get_can_mark(self, obj) -> bool:
        return self.context["view"].may_mark(obj)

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
    """A post as one child's parents see it; `context["records"]` holds that child's records by post id."""

    subject_name = serializers.CharField(source="subject.name", read_only=True, default=None)
    kind_label = serializers.CharField(source="get_kind_display", read_only=True)
    attachments = AttachmentSerializer(many=True, read_only=True)
    status = serializers.SerializerMethodField()
    comment = serializers.SerializerMethodField()
    messages = serializers.SerializerMethodField()

    class Meta:
        model = Homework
        fields = ["id", "kind", "kind_label", "subject_name", "date", "title", "body", "due_date", "attachments",
                  "status", "comment", "messages"]

    def _record(self, obj):
        return self.context.get("records", {}).get(obj.pk)

    def get_status(self, obj) -> str:
        record = self._record(obj)
        return record.status if record else ""

    def get_comment(self, obj) -> str:
        record = self._record(obj)
        return record.comment if record else ""

    def get_messages(self, obj) -> list:
        record = self._record(obj)
        return MessageSerializer(record.messages.all(), many=True).data if record else []
