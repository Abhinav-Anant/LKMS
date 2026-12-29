"""Student identity cards: nine credit-card sized (54 x 86 mm) cards on an A4 page, to cut out."""

import io

from PIL import Image, ImageOps
from reportlab.lib.colors import HexColor, black, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

from core.models import SchoolProfile
from exams.pdf import _fit, draw_logo

CARD_W, CARD_H = 54 * mm, 86 * mm
PER_PAGE = 9
PHOTO_W, PHOTO_H = 22 * mm, 28 * mm


def _photo(student):
    """The child's photo, cropped to the frame and shrunk so a whole school's cards stay a small file."""
    if not student.photo:
        return None
    try:
        with student.photo.open("rb") as handle, Image.open(handle) as image:
            image = ImageOps.exif_transpose(image).convert("RGB")
            image = ImageOps.fit(image, (260, 331))
            out = io.BytesIO()
            image.save(out, "JPEG", quality=85)
        out.seek(0)
        return ImageReader(out)
    except Exception:  # a missing or damaged photo must not stop the other cards printing
        return None


def _wrap(pdf, text, font, size, width, lines):
    words, out, line = text.split(), [], ""
    for word in words:
        trial = f"{line} {word}".strip()
        if line and pdf.stringWidth(trial, font, size) > width:
            out.append(line)
            line = word
        else:
            line = trial
    out.append(line)
    return [_fit(pdf, part, font, size, width) for part in out[:lines]]


def _card(pdf, school, enrollment, x, y):
    """Draw one card with its bottom-left corner at (x, y)."""
    student = enrollment.student
    top = y + CARD_H
    brand = HexColor(school.brand_colour)
    pdf.setStrokeColor(black)
    pdf.setLineWidth(0.3)
    pdf.rect(x, y, CARD_W, CARD_H)
    pdf.setFillColor(brand)
    pdf.rect(x, top - 15 * mm, CARD_W, 15 * mm, stroke=0, fill=1)
    has_logo = draw_logo(pdf, school, x + 2 * mm, top - 2.5 * mm, 10 * mm)
    text_x = x + (CARD_W + (11 * mm if has_logo else 0)) / 2
    text_w = CARD_W - (15 if has_logo else 4) * mm
    pdf.setFillColor(white)
    line_y = top - 5 * mm
    for part in _wrap(pdf, school.name, "Helvetica-Bold", 8, text_w, 2):
        pdf.setFont("Helvetica-Bold", 8)
        pdf.drawCentredString(text_x, line_y, part)
        line_y -= 3.2 * mm
    pdf.setFont("Helvetica", 5.5)
    pdf.drawCentredString(text_x, line_y, _fit(pdf, f"{school.district} {school.phone}".strip(), "Helvetica", 5.5, text_w))
    pdf.setFillColor(black)

    photo_x, photo_y = x + (CARD_W - PHOTO_W) / 2, top - 16.5 * mm - PHOTO_H
    photo = _photo(student)
    if photo:
        pdf.drawImage(photo, photo_x, photo_y, PHOTO_W, PHOTO_H)
    pdf.rect(photo_x, photo_y, PHOTO_W, PHOTO_H)
    if not photo:
        pdf.setFont("Helvetica", 6)
        pdf.drawCentredString(x + CARD_W / 2, photo_y + PHOTO_H / 2, "Photo")

    line_y = photo_y - 4.5 * mm
    pdf.setFont("Helvetica-Bold", 9)
    pdf.drawCentredString(x + CARD_W / 2, line_y, _fit(pdf, student.full_name, "Helvetica-Bold", 9, CARD_W - 4 * mm))
    line_y -= 4 * mm

    links = list(student.guardian_links.all())
    primary = next((link for link in links if link.is_primary_contact), links[0] if links else None)
    father = next((link.guardian.full_name for link in links if link.relationship == "father"), "")
    section = enrollment.section
    rows = [
        ("Class", f"{section.school_class.name} {section.name}"
                  + (f", roll {enrollment.roll_number}" if enrollment.roll_number else "")),
        ("Adm. no.", student.admission_number),
        ("DOB", student.date_of_birth.strftime("%d/%m/%Y")),
        ("Father", father or (primary.guardian.full_name if primary else "")),
        ("Mobile", primary.guardian.phone if primary else ""),
        ("Blood", student.blood_group),
    ]
    for label, value in rows:
        if not value:
            continue
        pdf.setFont("Helvetica", 6.5)
        pdf.drawString(x + 3 * mm, line_y, label)
        size = 6.5
        while size > 5 and pdf.stringWidth(str(value), "Helvetica-Bold", size) > CARD_W - 18 * mm:
            size -= 0.25  # long names get smaller letters before they are cut
        pdf.setFont("Helvetica-Bold", size)
        pdf.drawString(x + 16 * mm, line_y, _fit(pdf, value, "Helvetica-Bold", size, CARD_W - 18 * mm))
        line_y -= 3.1 * mm
    address = ", ".join(filter(None, [student.address_line.replace("\n", " "), student.city]))
    pdf.setFont("Helvetica", 6)
    for part in _wrap(pdf, address, "Helvetica", 6, CARD_W - 6 * mm, 2):
        if line_y < y + 10 * mm:
            break
        pdf.drawString(x + 3 * mm, line_y, part)
        line_y -= 2.8 * mm

    pdf.setFont("Helvetica", 6)
    pdf.drawString(x + 3 * mm, y + 3 * mm, f"Valid for {enrollment.session.name}")
    pdf.line(x + CARD_W - 22 * mm, y + 6 * mm, x + CARD_W - 3 * mm, y + 6 * mm)
    pdf.drawCentredString(x + CARD_W - 12.5 * mm, y + 3 * mm, "Principal")


def id_cards_pdf(enrollments) -> bytes:
    school = SchoolProfile.get()
    buf = io.BytesIO()
    pdf = canvas.Canvas(buf, pagesize=A4)
    pdf.setTitle("Identity cards")
    width, height = A4
    gap = 4 * mm
    start_x = (width - 3 * CARD_W - 2 * gap) / 2
    start_y = height - (height - 3 * CARD_H - 2 * gap) / 2
    for index, enrollment in enumerate(enrollments):
        place = index % PER_PAGE
        if index and place == 0:
            pdf.showPage()
        column, row = place % 3, place // 3
        _card(pdf, school, enrollment, start_x + column * (CARD_W + gap), start_y - (row + 1) * CARD_H - row * gap)
    pdf.showPage()
    pdf.save()
    return buf.getvalue()
