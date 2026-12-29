"""Bonafide certificates, identity cards and the admission register."""

from django.db.models import Q
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from academics.models import AcademicSession, Enrollment
from core import audit, sheets
from core.models import SchoolProfile
from core.permissions import Can, ReadOrManage, has_capability
from exams.views import PDF, pdf_download
from students.models import Student

from . import bonafide, idcards, register
from .models import BonafideCertificate
from .serializers import BonafideSerializer, CancelSerializer

MAX_CARDS = 1500


class BonafideViewSet(mixins.CreateModelMixin, mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    serializer_class = BonafideSerializer
    permission_classes = [IsAuthenticated, ReadOrManage]
    view_capability = "students.view"
    manage_capability = "bonafide.issue"
    filterset_fields = ["student"]
    queryset = BonafideCertificate.objects.none()

    def get_queryset(self):
        qs = BonafideCertificate.objects.select_related("student")
        search = self.request.query_params.get("search", "").strip()
        if search:
            qs = qs.filter(Q(student__first_name__icontains=search) | Q(student__last_name__icontains=search)
                           | Q(student__admission_number__icontains=search) | Q(number__icontains=search))
        return qs

    def create(self, request, *args, **kwargs):
        data = self.get_serializer(data=request.data)
        data.is_valid(raise_exception=True)
        try:
            certificate = bonafide.issue(data.validated_data["student"], data.validated_data["purpose"], request.user)
        except ValueError as error:
            raise ValidationError({"student": [str(error)]}) from error
        audit.record(request, "bonafide.issued", certificate, number=certificate.number)
        return Response(self.get_serializer(certificate).data, status=201)

    @extend_schema(request=CancelSerializer, responses=BonafideSerializer)
    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        if not has_capability(request.user, "bonafide.cancel"):
            raise PermissionDenied("Only the principal can cancel a certificate.")
        certificate = self.get_object()
        if certificate.cancelled_at:
            raise ValidationError("This certificate is already cancelled.")
        data = CancelSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        certificate.cancelled_at, certificate.cancel_reason = timezone.now(), data.validated_data["reason"]
        certificate.save(update_fields=["cancelled_at", "cancel_reason"])
        audit.record(request, "bonafide.cancelled", certificate, reason=certificate.cancel_reason)
        return Response(self.get_serializer(certificate).data)

    @extend_schema(responses=PDF)
    @action(detail=True, methods=["get"])
    def pdf(self, request, pk=None):
        certificate = self.get_object()
        # The POST permission does not apply to printing, so it is checked here.
        if not has_capability(request.user, "bonafide.issue"):
            raise PermissionDenied("You do not have permission to print certificates.")
        audit.record(request, "bonafide.printed", certificate)
        return pdf_download(bonafide.pdf(certificate), f"{certificate.number.replace('/', '-')}.pdf")


def _id(request, name):
    value = request.query_params.get(name)
    if value and not value.isdigit():
        raise ValidationError({name: "Choose from the list."})
    return value


class IdCardsView(APIView):
    """Identity cards for one student (?student=), a section (?section=), a class (?school_class=) or everyone (?all=1)."""

    permission_classes = [IsAuthenticated, Can("students.view")]

    @extend_schema(responses=PDF)
    def get(self, request):
        session = AcademicSession.current()
        qs = Enrollment.objects.filter(session=session, status__in=Enrollment.IN_CLASS, student__status=Student.Status.ACTIVE)
        chosen = {name: _id(request, name) for name in ("student", "section", "school_class")}
        lookups = {"student": "student_id", "section": "section_id", "school_class": "section__school_class_id"}
        filters = {lookups[name]: value for name, value in chosen.items() if value}
        if not filters and request.query_params.get("all") != "1":
            raise ValidationError("Choose a student, a section or a class.")
        enrollments = list(
            qs.filter(**filters).select_related("student", "session", "section__school_class")
            .prefetch_related("student__guardian_links__guardian")
            .order_by("section__school_class__order", "section__name", "roll_number", "student__first_name")
        )
        if not enrollments:
            raise ValidationError("No studying students match.")
        if len(enrollments) > MAX_CARDS:
            raise ValidationError(f"Print at most {MAX_CARDS} cards at a time, a class at a time.")
        audit.record(request, "students.id_cards_printed", SchoolProfile.get(), count=len(enrollments), **filters)
        return pdf_download(idcards.id_cards_pdf(enrollments), "id-cards.pdf")


class RegisterView(APIView):
    """The admission register as a printable PDF, or a spreadsheet with ?download=xlsx."""

    permission_classes = [IsAuthenticated, Can("students.view")]

    @extend_schema(responses=PDF)
    def get(self, request):
        table = register.rows()
        as_sheet = request.query_params.get("download") == "xlsx"
        audit.record(request, "students.register_printed", SchoolProfile.get(), students=len(table), xlsx=as_sheet)
        if as_sheet:
            content = sheets.workbook(("Admission register", register.HEADINGS, table))
            return sheets.download(content, "admission-register.xlsx")
        return pdf_download(register.pdf(table), "admission-register.pdf")
