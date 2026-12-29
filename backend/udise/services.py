"""The UDISE+ export, in the order of the student section of the Data Capture Format 2025-26.

UDISE+ takes student data by typing into its portal, so codes are written with their
meaning ("1-Male") for whoever keys them in, and a second sheet lists what is missing.
"""

from collections import Counter, defaultdict

from django.db.models import Sum

from academics.models import Enrollment
from attendance.models import AttendanceRecord
from core import sheets
from rte.models import RteClaim

from .models import ApaarConsent, Distance, Education, Minority

NO_AADHAAR = "999999999999"  # what the format asks for when a child has none
SOCIAL = {"general": "1-General", "sc": "2-SC", "st": "3-ST", "obc": "4-OBC", "mbc": "4-OBC", "ews": "1-General"}
GENDER = {"M": "1-Male", "F": "2-Female", "O": "3-Transgender"}
RESULT = {"promoted": "1-Promoted/Passed", "passed_out": "1-Promoted/Passed", "detained": "3-Not promoted/Repeater"}

HEADINGS = [
    "Class", "Section", "PEN", "APAAR ID", "APAAR consent", "Student name", "Gender", "Date of birth",
    "Mother's name", "Father's name", "Guardian's name", "Student Aadhaar", "Name as per Aadhaar", "Address",
    "PIN code", "Mobile", "Alternate mobile", "Email", "Mother tongue", "Social category", "Minority group",
    "BPL", "AAY", "EWS / disadvantaged", "CWSN", "Type of impairment", "Disability %", "UDID", "Indian national",
    "Out-of-school child", "Blood group", "Admission number", "Admission date", "Medium",
    "Previous year: schooling", "Previous year: class", "Admitted under RTE 12(1)(c)", "RTE amount claimed",
    "Previous year: result", "Previous year: days attended", "Height (cm)", "Weight (kg)",
    "Distance from school", "Parent's highest education",
]


def latest_consents(student_ids) -> dict:
    latest = {}
    for consent in ApaarConsent.objects.filter(student_id__in=student_ids).order_by("recorded_at", "pk"):
        latest[consent.student_id] = consent
    return latest


def _yes_no(value):
    return "" if value is None else ("1-Yes" if value else "2-No")


def _coded(choices, code):
    return f"{code}-{choices(code).label}" if code else ""


def _date(value):
    return value.strftime("%d/%m/%Y") if value else ""


def export(session, enrollments) -> tuple[bytes, int]:
    """Build the workbook for these enrolments of `session`. Returns (file, number of students)."""
    enrollments = list(
        enrollments.select_related("student__udise", "section__school_class")
        .prefetch_related("student__guardian_links__guardian")
        .order_by("section__school_class__order", "section__name", "roll_number", "student__first_name")
    )
    ids = [e.student_id for e in enrollments]
    consents = latest_consents(ids)
    previous = {}
    for e in (Enrollment.objects.filter(student_id__in=ids, session__start_date__lt=session.start_date)
              .select_related("section__school_class", "session").order_by("session__start_date")):
        previous[e.student_id] = e
    days = defaultdict(Counter)
    for student_id, session_id, status in (AttendanceRecord.objects.filter(student_id__in=ids)
                                           .values_list("student_id", "section__session_id", "status")):
        days[(student_id, session_id)][status] += 1
    claimed = dict(RteClaim.objects.filter(session=session, seat__student_id__in=ids).order_by()
                   .values_list("seat__student_id").annotate(total=Sum("claimed_amount")))

    rows, missing = [], []
    for e in enrollments:
        s = e.student
        u = getattr(s, "udise", None)
        consent = consents.get(s.pk)
        consented = consent is not None and consent.decision == ApaarConsent.Decision.GIVEN
        names = {"father": "", "mother": "", "guardian": ""}
        primary = None
        for link in s.guardian_links.all():
            names[link.relationship] = names[link.relationship] or link.guardian.full_name
            if primary is None or link.is_primary_contact:
                primary = link.guardian
        before = previous.get(s.pk)
        if before:
            schooling = "1-Same school"
        else:
            schooling = "2-Other school" if s.previous_school else ""
        earlier = days.get((s.pk, before.session_id)) if before else None

        def get(name, default=""):
            return getattr(u, name) if u else default

        rows.append([
            e.section.school_class.name, e.section.name, get("pen"), get("apaar_id") if consented else "",
            consent.get_decision_display() if consent else "Not asked",
            s.full_name.upper(), GENDER[s.gender], _date(s.date_of_birth),
            names["mother"], names["father"], names["guardian"],
            s.aadhaar_number or NO_AADHAAR, get("name_as_per_aadhaar"),
            ", ".join(filter(None, [s.address_line, s.city, s.district, s.state])), s.pincode,
            primary.phone if primary else "", primary.alternate_phone if primary else "",
            primary.email if primary else "", s.mother_tongue, SOCIAL.get(s.category, ""),
            _coded(Minority, get("minority")), _yes_no(get("bpl", None)), _yes_no(get("aay", None)),
            _yes_no(get("ews_disadvantaged", None)), _yes_no(get("cwsn", None)), get("impairment_type"),
            get("disability_percent", None), get("udid_number"),
            _yes_no(s.nationality.strip().lower() == "indian"), _yes_no(get("out_of_school", None)), s.blood_group,
            s.admission_number, _date(s.admission_date), get("medium"), schooling,
            before.section.school_class.name if before else "", _yes_no(s.is_rte),
            claimed.get(s.pk) if s.is_rte else None, RESULT.get(before.status, "") if before else "",
            earlier["present"] + earlier["late"] if earlier else None,
            get("height_cm", None), get("weight_kg", None),
            _coded(Distance, get("distance")), _coded(Education, get("parent_education")),
        ])

        gaps = [label for label, value in [
            ("PEN", get("pen")), ("Mother's name", names["mother"]), ("Father's name", names["father"]),
            ("Student Aadhaar", s.aadhaar_number), ("Name as per Aadhaar", get("name_as_per_aadhaar")),
            ("Mobile", primary.phone if primary else ""), ("Mother tongue", s.mother_tongue),
            ("Minority group", get("minority")), ("BPL", get("bpl", None)), ("CWSN", get("cwsn", None)),
            ("EWS / disadvantaged", get("ews_disadvantaged", None)), ("Medium", get("medium")),
            ("Blood group", s.blood_group), ("Height", get("height_cm", None)), ("Weight", get("weight_kg", None)),
        ] if value in ("", None)]
        if consent is None:
            gaps.append("APAAR consent form")
        elif consented and not get("apaar_id"):
            gaps.append("APAAR ID")
        if gaps:
            missing.append([e.section.school_class.name, e.section.name, s.admission_number, s.full_name, ", ".join(gaps)])

    book = sheets.workbook(
        ("Students", HEADINGS, rows),
        ("Missing", ["Class", "Section", "Admission number", "Student name", "Still needed"], missing),
    )
    return book, len(rows)
