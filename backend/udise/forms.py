"""The paper APAAR consent / refusal form a parent signs, filled in with the child's details.

Follows the headings of the Ministry of Education's form. Check the wording against the
current form on the APAAR site before relying on it.
"""

import io

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

from core.models import SchoolProfile
from exams.pdf import school_header


def _draw(pdf, school, student, enrollment):
    width, height = A4
    left, right = 18 * mm, width - 18 * mm
    style = getSampleStyleSheet()["BodyText"]
    style.fontSize, style.leading = 10, 14
    y = school_header(pdf, school, width, height - 20 * mm) - 4 * mm
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawCentredString(width / 2, y, "PARENTAL CONSENT / REFUSAL FOR APAAR ID")
    y -= 12 * mm

    def line(text):
        nonlocal y
        pdf.setFont("Helvetica", 10)
        pdf.drawString(left, y, text)
        y -= 8 * mm

    def para(text):
        nonlocal y
        block = Paragraph(text, style)
        _, h = block.wrap(right - left, y)
        block.drawOn(pdf, left, y - h + 3 * mm)
        y -= h + 4 * mm

    section = f"{enrollment.section.school_class.name} {enrollment.section.name}" if enrollment else ""
    line(f"Student: {student.full_name}    Admission no.: {student.admission_number}    Class: {section}")
    line("Parent / guardian name: ______________________________   Relationship: ______________")
    line("Identity proof (tick): Aadhaar / PAN / Voter ID / Driving licence    No.: _______________________")
    para("APAAR (Automated Permanent Academic Account Registry) is a <b>voluntary</b> lifelong number for a "
         "student's academic records. Choose <b>one</b> of the two options below.")
    para("[&nbsp;&nbsp;&nbsp;] <b>A. I consent</b> to the Ministry of Education using my child's Aadhaar (or other "
         "government identity) details to create an APAAR ID and a DigiLocker account. The Aadhaar number is to be "
         "masked and kept confidential.")
    para("[&nbsp;&nbsp;&nbsp;] I also consent to the academic record being used for scholarship portals and talent "
         "or skill identification agencies (optional).")
    para("[&nbsp;&nbsp;&nbsp;] <b>B. I do not consent.</b> Please do not create an APAAR ID for my child. I understand "
         "that refusing does not affect admission, promotion or any government benefit.")
    para("I can change or withdraw this choice later by writing to the school, or to the data protection officer "
         "at apaarsupport@ciet.nic.in.")
    y -= 10 * mm
    line("Signature of parent / guardian: ______________________")
    line("Date: ______________          Place: ______________")
    y -= 10 * mm
    para("<b>For school use</b>")
    line("Recorded in LKMS and UDISE+ as:  consent given / refused        Date: ______________")
    line("Principal's signature and seal: ______________________")


def consent_forms_pdf(enrollments_or_students) -> bytes:
    """One page per (student, enrolment) pair."""
    school = SchoolProfile.get()
    buf = io.BytesIO()
    pdf = canvas.Canvas(buf, pagesize=A4)
    pdf.setTitle("APAAR consent forms")
    for student, enrollment in enrollments_or_students:
        _draw(pdf, school, student, enrollment)
        pdf.showPage()
    pdf.save()
    return buf.getvalue()
