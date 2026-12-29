"""What UDISE+ asks about a student beyond the admission record, and the parent's answer on APAAR."""

from django.conf import settings
from django.core.validators import MaxValueValidator, RegexValidator
from django.db import models

PEN = RegexValidator(r"^\d{11}$", "PEN is 11 digits.")
APAAR = RegexValidator(r"^\d{12}$", "APAAR ID is 12 digits.")


class Minority(models.TextChoices):
    MUSLIM = "1", "Muslim"
    CHRISTIAN = "2", "Christian"
    SIKH = "3", "Sikh"
    BUDDHIST = "4", "Buddhist"
    PARSI = "5", "Parsi"
    JAIN = "6", "Jain"
    NONE = "7", "Not applicable"


class Distance(models.TextChoices):
    UNDER_1 = "1", "Under 1 km"
    TO_3 = "2", "1 to 3 km"
    TO_5 = "3", "3 to 5 km"
    OVER_5 = "4", "Over 5 km"


class Education(models.TextChoices):
    PRIMARY = "1", "Primary"
    UPPER_PRIMARY = "2", "Upper primary"
    SECONDARY = "3", "Secondary"
    HIGHER_SECONDARY = "4", "Higher secondary"
    ABOVE = "5", "Above higher secondary"
    NONE = "6", "No schooling"


class UdiseProfile(models.Model):
    student = models.OneToOneField("students.Student", on_delete=models.CASCADE, related_name="udise")
    pen = models.CharField("PEN", max_length=11, blank=True, validators=[PEN])
    apaar_id = models.CharField("APAAR ID", max_length=12, blank=True, validators=[APAAR])
    name_as_per_aadhaar = models.CharField(max_length=100, blank=True)
    medium = models.CharField("medium of instruction", max_length=30, blank=True)
    minority = models.CharField(max_length=1, choices=Minority.choices, blank=True)
    bpl = models.BooleanField("below poverty line", null=True, blank=True)
    aay = models.BooleanField("Antyodaya (AAY) family", null=True, blank=True)
    ews_disadvantaged = models.BooleanField("EWS or disadvantaged group", null=True, blank=True)
    cwsn = models.BooleanField("child with special needs", null=True, blank=True)
    impairment_type = models.CharField(max_length=100, blank=True)
    disability_percent = models.PositiveSmallIntegerField(null=True, blank=True, validators=[MaxValueValidator(100)])
    udid_number = models.CharField(max_length=30, blank=True)
    out_of_school = models.BooleanField("was out of school", null=True, blank=True)
    height_cm = models.PositiveSmallIntegerField(null=True, blank=True, validators=[MaxValueValidator(250)])
    weight_kg = models.PositiveSmallIntegerField(null=True, blank=True, validators=[MaxValueValidator(200)])
    distance = models.CharField(max_length=1, choices=Distance.choices, blank=True)
    parent_education = models.CharField(max_length=1, choices=Education.choices, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "UDISE+ profile"
        constraints = [
            models.UniqueConstraint(fields=["pen"], condition=~models.Q(pen=""), name="unique_pen"),
            models.UniqueConstraint(fields=["apaar_id"], condition=~models.Q(apaar_id=""), name="unique_apaar_id"),
        ]

    def __str__(self):
        return f"UDISE+ details of {self.student.full_name}"


class ApaarConsent(models.Model):
    """One answer from a parent about APAAR. Entries are only added; the newest one stands."""

    class Decision(models.TextChoices):
        GIVEN = "given", "Consent given"
        REFUSED = "refused", "Refused"
        WITHDRAWN = "withdrawn", "Consent withdrawn"

    class Proof(models.TextChoices):
        AADHAAR = "aadhaar", "Aadhaar"
        PAN = "pan", "PAN"
        VOTER = "voter", "Voter ID"
        LICENCE = "licence", "Driving licence"

    student = models.ForeignKey("students.Student", on_delete=models.CASCADE, related_name="apaar_consents")
    decision = models.CharField(max_length=10, choices=Decision.choices)
    signed_by = models.CharField(max_length=100, help_text="Parent or guardian who signed the form")
    relationship = models.CharField(max_length=30)
    proof_type = models.CharField(max_length=10, choices=Proof.choices, blank=True)
    # Only the end of the number is kept: enough to match the signed paper form.
    proof_last4 = models.CharField(max_length=4, blank=True, validators=[RegexValidator(r"^[0-9A-Za-z]{4}$", "Give the last 4 characters.")])
    signed_on = models.DateField()
    note = models.CharField(max_length=200, blank=True)
    recorded_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-recorded_at", "-pk"]
        verbose_name = "APAAR consent"

    def __str__(self):
        return f"APAAR {self.get_decision_display().lower()}: {self.student.full_name}"
