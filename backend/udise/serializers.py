from django.utils import timezone
from rest_framework import serializers

from .models import ApaarConsent, UdiseProfile


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UdiseProfile
        exclude = ["id", "student", "updated_at"]

    def validate(self, attrs):
        student = self.context["student"]
        for name, label in (("pen", "PEN"), ("apaar_id", "APAAR ID")):
            value = attrs.get(name)
            if value and UdiseProfile.objects.filter(**{name: value}).exclude(student=student).exists():
                raise serializers.ValidationError({name: f"Another student already has this {label}."})
        apaar = attrs.get("apaar_id")
        if apaar and apaar != getattr(self.instance, "apaar_id", ""):
            latest = student.apaar_consents.first()
            if latest is None or latest.decision != ApaarConsent.Decision.GIVEN:
                raise serializers.ValidationError(
                    {"apaar_id": "Record the parent's consent before saving an APAAR ID."})
        return attrs


class ConsentSerializer(serializers.ModelSerializer):
    decision_label = serializers.CharField(source="get_decision_display", read_only=True)

    class Meta:
        model = ApaarConsent
        fields = ["id", "decision", "decision_label", "signed_by", "relationship", "proof_type", "proof_last4",
                  "signed_on", "note", "recorded_at"]
        read_only_fields = ["recorded_at"]

    def validate(self, attrs):
        if attrs["signed_on"] > timezone.localdate():
            raise serializers.ValidationError({"signed_on": "This date is in the future."})
        latest = self.context["student"].apaar_consents.first()
        if attrs["decision"] == ApaarConsent.Decision.WITHDRAWN and (
                latest is None or latest.decision != ApaarConsent.Decision.GIVEN):
            raise serializers.ValidationError({"decision": "There is no consent to withdraw."})
        return attrs
