"""The admission (scholar) register: every child ever admitted, in S.R. number order."""

import io
import re
from xml.sax.saxutils import escape

from django.utils import timezone
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Table, TableStyle

from academics.models import AcademicSession, Enrollment
from core.models import SchoolProfile
from students.models import Student

from .models import TransferCertificate
from .words import date_words

HEADINGS = [
    "S.R. no.", "Admitted on", "Name of student", "Father's name", "Mother's name", "Date of birth",
    "Date of birth in words", "Gender", "Category", "Religion", "Address", "Previous school",
    "Class admitted to", "Present / last class", "Date of leaving", "TC no.", "Remarks",
]


def _natural(number):
    return [(0, int(part)) if part.isdigit() else (1, part) for part in re.split(r"(\d+)", number) if part]


def _date(value):
    return value.strftime("%d/%m/%Y") if value else ""


def rows(students=None):
    students = list(
        (students if students is not None else Student.objects.all())
        .select_related("admitted_in_class", "rte_seat").prefetch_related("guardian_links__guardian")
    )
    students.sort(key=lambda s: _natural(s.admission_number))
    last = {}
    # A child promoted early already has a place in a session yet to start; that is not a class they have sat in.
    current = AcademicSession.current()
    started = max(timezone.localdate(), current.start_date) if current else timezone.localdate()
    for e in (Enrollment.objects.filter(student__in=students).select_related("section__school_class", "session")
              .order_by("session__start_date")):
        if e.session.start_date <= started or e.student_id not in last:
            last[e.student_id] = e
    tcs = {t.student_id: t for t in TransferCertificate.objects.filter(student__in=students, status="issued")}
    table = []
    for s in students:
        names = {}
        for link in s.guardian_links.all():
            names.setdefault(link.relationship, link.guardian.full_name)
        tc, e = tcs.get(s.pk), last.get(s.pk)
        remarks = []
        if getattr(s, "rte_seat", None):
            remarks.append("RTE")
        if s.status != Student.Status.ACTIVE and not tc:
            remarks.append(s.get_status_display())
        table.append([
            s.admission_number, _date(s.admission_date), s.full_name, names.get("father", names.get("guardian", "")),
            names.get("mother", ""), _date(s.date_of_birth), date_words(s.date_of_birth), s.get_gender_display(),
            s.get_category_display(), s.religion,
            ", ".join(filter(None, [s.address_line.replace("\n", " "), s.city, s.district, s.pincode])),
            s.previous_school, s.admitted_in_class.name, e.section.school_class.name if e else "",
            _date(tc.leaving_date) if tc else "", tc.number if tc else "", ", ".join(remarks),
        ])
    return table


# The printed register has fewer, wider columns than the spreadsheet: (heading, width in mm, source columns).
PRINT = [
    ("S.R. no.", 14, [0]), ("Admitted on, class", 20, [1, 12]), ("Name of student", 30, [2]),
    ("Father / mother", 32, [3, 4]), ("Date of birth", 33, [5, 6]), ("Gender, category, religion", 22, [7, 8, 9]),
    ("Address", 42, [10]), ("Previous school", 25, [11]), ("Last class", 15, [13]),
    ("Left on, TC no.", 27, [14, 15]), ("Remarks", 17, [16]),
]


def pdf(table) -> bytes:
    school = SchoolProfile.get()
    style = getSampleStyleSheet()["BodyText"]
    style.fontSize, style.leading = 6.8, 8.2
    head = getSampleStyleSheet()["BodyText"]
    head.fontName, head.fontSize, head.leading = "Helvetica-Bold", 7, 8.4

    data = [[Paragraph(title, head) for title, _, _ in PRINT]]
    for row in table:
        data.append([Paragraph("<br/>".join(escape(str(row[i])) for i in cols if row[i]), style) for _, _, cols in PRINT])
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4), leftMargin=8 * mm, rightMargin=8 * mm,
                            topMargin=20 * mm, bottomMargin=12 * mm, title="Admission register")

    def frame(page, document):
        width, height = landscape(A4)
        page.setFont("Helvetica-Bold", 12)
        page.drawCentredString(width / 2, height - 10 * mm, f"{school.name}: Admission register")
        page.setFont("Helvetica", 7.5)
        udise = f"UDISE {school.udise_code}    " if school.udise_code else ""
        page.drawCentredString(width / 2, height - 15 * mm, f"{udise}Printed on {timezone.localdate():%d/%m/%Y}")
        page.drawRightString(width - 8 * mm, 6 * mm, f"Page {document.page}")

    grid = Table(data, colWidths=[w * mm for _, w, _ in PRINT], repeatRows=1)
    grid.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.4, colors.black), ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e5e7eb")),
        ("LEFTPADDING", (0, 0), (-1, -1), 2), ("RIGHTPADDING", (0, 0), (-1, -1), 2),
    ]))
    doc.build([grid], onFirstPage=frame, onLaterPages=frame)
    return buf.getvalue()
