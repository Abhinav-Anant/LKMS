from django.db import transaction
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from academics.models import AcademicSession, Enrollment
from core import audit, sheets
from core.permissions import Can, ReadOrManage
from exams.views import pdf_download
from students.models import Student

from . import services
from .forms import consent_forms_pdf
from .models import UdiseProfile
from .serializers import ConsentSerializer, ProfileSerializer


def _current_enrollments(request):
    """The current session's students, narrowed by ?section= or ?school_class=."""
    session = AcademicSession.current()
    if session is None:
        raise ValidationError({"session": "No current session is set."})
    qs = Enrollment.objects.filter(session=session, status=Enrollment.Status.ACTIVE)
    for param, lookup in (("section", "section_id"), ("school_class", "section__school_class_id"), ("student", "student_id")):
        value = request.query_params.get(param)
        if value:
            if not value.isdigit():
                raise ValidationError({param: "Choose from the list."})
            qs = qs.filter(**{lookup: value})
    return session, qs


class _StudentView(APIView):
    permission_classes = [IsAuthenticated, ReadOrManage]
    view_capability = "students.view"
    manage_capability = "students.edit"

    def payload(self, student):
        profile = UdiseProfile.objects.filter(student=student).first()
        consents = student.apaar_consents.all()
        return {
            "profile": ProfileSerializer(profile or UdiseProfile(student=student)).data,
            "consents": ConsentSerializer(consents, many=True).data,
            "apaar_status": consents[0].decision if consents else "not_asked",
        }


class ProfileView(_StudentView):
    def get(self, request, student_id):
        return Response(self.payload(get_object_or_404(Student, pk=student_id)))

    @extend_schema(request=ProfileSerializer)
    @transaction.atomic
    def patch(self, request, student_id):
        student = get_object_or_404(Student.objects.select_for_update(), pk=student_id)
        profile = UdiseProfile.objects.filter(student=student).first() or UdiseProfile(student=student)
        data = ProfileSerializer(profile, data=request.data, partial=True, context={"student": student})
        data.is_valid(raise_exception=True)
        data.save()
        audit.record(request, "udise.updated", student, changed=sorted(data.validated_data))
        return Response(self.payload(student))


class ConsentView(_StudentView):
    @extend_schema(request=ConsentSerializer)
    @transaction.atomic
    def post(self, request, student_id):
        student = get_object_or_404(Student.objects.select_for_update(), pk=student_id)
        data = ConsentSerializer(data=request.data, context={"student": student})
        data.is_valid(raise_exception=True)
        consent = data.save(student=student, recorded_by=request.user)
        audit.record(request, f"udise.apaar_{consent.decision}", student, signed_by=consent.signed_by)
        return Response(self.payload(student), status=201)


class ConsentFormView(APIView):
    """Blank consent forms, filled with the child's name, for a student, section or class."""

    permission_classes = [IsAuthenticated, Can("students.view")]

    def get(self, request):
        _, qs = _current_enrollments(request)
        pairs = [(e.student, e) for e in qs.select_related("student", "section__school_class")
                 .order_by("section__school_class__order", "section__name", "roll_number")]
        if not pairs:
            raise ValidationError("No students found.")
        return pdf_download(consent_forms_pdf(pairs), "apaar-consent-forms.pdf")


class ExportView(APIView):
    """The UDISE+ sheet. It holds full Aadhaar numbers, so only those who may see them can download it."""

    permission_classes = [IsAuthenticated, Can("students.view_sensitive")]

    def get(self, request):
        session, qs = _current_enrollments(request)
        content, count = services.export(session, qs)
        audit.record(request, "udise.exported", session, students=count, filters=dict(request.query_params.items()))
        return sheets.download(content, f"udise-{session.name}.xlsx")
