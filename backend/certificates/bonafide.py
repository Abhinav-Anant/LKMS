"""Bonafide certificates: numbered per session and frozen as printed."""

import io
from datetime import date

from django.db import transaction
from django.utils import timezone
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph
from xml.sax.saxutils import escape

from academics.models import AcademicSession, Enrollment
from core.models import Counter, SchoolProfile
from exams.pdf import school_header

from .models import BonafideCertificate
from .services import snapshot


@transaction.atomic
def issue(student, purpose, user):
    session = AcademicSession.current()
    enrollment = (Enrollment.objects.filter(student=student, session=session, status=Enrollment.Status.ACTIVE)
                  .select_related("section__school_class").first())
    if student.status != student.Status.ACTIVE or enrollment is None:
        raise ValueError("A bonafide certificate can only be given to a child studying in the current session.")
    details = snapshot(student)
    details.update(last_class=enrollment.section.school_class.name, section=enrollment.section.name,
                   last_session=session.name)
    number = f"BON/{session.name}/{Counter.take(f'bonafide:{session.name}'):04d}"
    return BonafideCertificate.objects.create(
        student=student, number=number, purpose=purpose, issued_on=timezone.localdate(), issued_by=user, details=details)


def _d(value):
    return date.fromisoformat(value).strftime("%d/%m/%Y") if value else "-"


def pdf(certificate) -> bytes:
    d, school = certificate.details, SchoolProfile.get()
    buf = io.BytesIO()
    page = canvas.Canvas(buf, pagesize=A4)
    width, height = A4
    left, right = 22 * mm, width - 22 * mm
    page.setTitle(f"Bonafide certificate {certificate.number}")
    y = school_header(page, school, width, height - 22 * mm) - 14 * mm
    page.setFont("Helvetica-Bold", 14)
    page.drawCentredString(width / 2, y, "BONAFIDE CERTIFICATE")
    if certificate.cancelled_at:
        page.setFont("Helvetica-Bold", 11)
        page.drawCentredString(width / 2, y - 6 * mm, f"CANCELLED: {certificate.cancel_reason}"[:90])
        y -= 6 * mm
    y -= 14 * mm
    page.setFont("Helvetica", 10.5)
    page.drawString(left, y, f"No.: {certificate.number}")
    page.drawRightString(right, y, f"Date: {certificate.issued_on:%d/%m/%Y}")
    y -= 12 * mm

    def esc(key):
        return escape(str(d.get(key) or "-"))

    parents = " and ".join(filter(None, [
        f"<b>Shri {esc('father_name')}</b>" if d.get("father_name") else "",
        f"<b>Smt. {esc('mother_name')}</b>" if d.get("mother_name") else "",
    ])) or f"<b>{esc('guardian_name')}</b> (guardian)"
    child = {"Male": "son of", "Female": "daughter of"}.get(d.get("gender"), "child of")
    if not d.get("father_name") and not d.get("mother_name"):
        child = "ward of"
    text = (
        f"This is to certify that <b>{esc('name')}</b>, {child} {parents}, is a bonafide student of this school. "
        f"The student is studying in <b>{esc('last_class')} {esc('section')}</b> in the session {esc('last_session')}. "
        f"As per the school's admission register, the admission number is <b>{esc('admission_number')}</b>, the date of "
        f"admission is {_d(d.get('admission_date'))} and the date of birth is <b>{_d(d.get('date_of_birth'))}</b> "
        f"({esc('date_of_birth_words')})."
        f"<br/><br/>This certificate is issued on request for the purpose of: {escape(certificate.purpose)}."
    )
    style = getSampleStyleSheet()["BodyText"]
    style.fontSize, style.leading, style.alignment = 12, 20, 4  # justified
    block = Paragraph(text, style)
    _, h = block.wrap(right - left, y)
    block.drawOn(page, left, y - h)

    sig_y = 55 * mm
    page.line(right - 60 * mm, sig_y, right, sig_y)
    page.setFont("Helvetica", 10)
    page.drawCentredString(right - 30 * mm, sig_y - 5 * mm, "Principal (with seal)")
    page.showPage()
    page.save()
    return buf.getvalue()
