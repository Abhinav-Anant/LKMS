import csv

from django.db.models import Sum
from django.http import HttpResponse
from django.utils import timezone
from django.utils.dateparse import parse_date
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema, inline_serializer
from rest_framework import mixins, serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from core import audit
from core.errors import as_api_errors
from core.permissions import Can, ReadOrManage
from core.storage import private_file_response
from fees.models import Payment

from . import services
from .models import Expense, ExpenseCategory
from .serializers import CancelExpenseSerializer, ExpenseCategorySerializer, ExpenseSerializer


class CategoryViewSet(mixins.ListModelMixin, mixins.CreateModelMixin, mixins.UpdateModelMixin, viewsets.GenericViewSet):
    permission_classes = [ReadOrManage]
    view_capability = "expenses.view"
    manage_capability = "expenses.record"
    pagination_class = None
    queryset = ExpenseCategory.objects.all()
    serializer_class = ExpenseCategorySerializer
    http_method_names = ["get", "post", "patch", "head", "options"]


def _csv_safe(value):
    """Stop a spreadsheet from running typed text as a formula."""
    text = str(value)
    return "'" + text if text.startswith(("=", "+", "-", "@", "\t", "\r")) else text


class ExpenseViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, mixins.CreateModelMixin, viewsets.GenericViewSet):
    serializer_class = ExpenseSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    filterset_fields = {"spent_on": ["gte", "lte"], "category": ["exact"], "mode": ["exact"], "status": ["exact"]}
    search_fields = ["voucher_number", "paid_to", "description", "reference"]

    def get_permissions(self):
        capability = {"create": "expenses.record", "cancel": "expenses.cancel"}.get(self.action, "expenses.view")
        return [Can(capability)()]

    def get_queryset(self):
        return Expense.objects.select_related("category", "recorded_by", "cancelled_by")

    def perform_create(self, serializer):
        serializer.instance = services.record(self.request, **serializer.validated_data)

    @extend_schema(request=CancelExpenseSerializer, responses=ExpenseSerializer)
    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        serializer = CancelExpenseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        with as_api_errors():
            expense = services.cancel(request, self.get_object(), serializer.validated_data["reason"])
        return Response(ExpenseSerializer(self.get_queryset().get(pk=expense.pk)).data, status=status.HTTP_200_OK)

    @extend_schema(responses={(200, "application/octet-stream"): OpenApiTypes.BINARY})
    @action(detail=True, methods=["get"])
    def bill(self, request, pk=None):
        expense = self.get_object()
        if not expense.bill:
            raise NotFound("No bill was attached to this expense.")
        audit.record(request, "expenses.bill_viewed", expense)
        return private_file_response(expense.bill, expense.bill_type, expense.voucher_number)

    @extend_schema(responses={(200, "text/csv"): OpenApiTypes.STR})
    @action(detail=False, methods=["get"])
    def export(self, request):
        """Every entry matching the list filters, as a CSV file for the accountant."""
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = 'attachment; filename="expenses.csv"'
        response["Cache-Control"] = "private, no-store"
        response.write("\ufeff")  # lets Excel read the file as UTF-8
        writer = csv.writer(response)
        writer.writerow([
            "Voucher", "Date", "Category", "Paid to", "Description", "Mode", "Reference", "Amount", "Status",
            "Recorded by", "Cancel reason",
        ])
        for e in self.filter_queryset(self.get_queryset()).order_by("spent_on", "id"):
            writer.writerow([_csv_safe(v) for v in (
                e.voucher_number, e.spent_on.isoformat(), e.category.name, e.paid_to, e.description,
                e.get_mode_display(), e.reference, e.amount, e.get_status_display(), e.recorded_by or "",
                e.cancel_reason,
            )])
        audit.record(request, "expenses.exported", request.user)
        return response


def _day(request, name, default):
    raw = request.query_params.get(name)
    if not raw:
        return default
    try:
        day = parse_date(raw)
    except ValueError:
        day = None
    if day is None:
        raise ValidationError({name: "Enter a date as YYYY-MM-DD."})
    return day


class SummaryView(APIView):
    """Fees received against money spent between two dates (this month unless told otherwise)."""

    permission_classes = [Can("expenses.view")]

    @extend_schema(
        parameters=[
            OpenApiParameter("from", OpenApiTypes.DATE, required=False),
            OpenApiParameter("to", OpenApiTypes.DATE, required=False),
        ],
        responses=inline_serializer("ExpenseSummary", {
            "from": serializers.DateField(),
            "to": serializers.DateField(),
            "fees_received": serializers.DecimalField(max_digits=12, decimal_places=2),
            "spent": serializers.DecimalField(max_digits=12, decimal_places=2),
            "difference": serializers.DecimalField(max_digits=12, decimal_places=2),
            "by_category": serializers.ListField(child=serializers.DictField()),
            "by_mode": serializers.ListField(child=serializers.DictField()),
        }),
    )
    def get(self, request):
        today = timezone.localdate()
        start = _day(request, "from", today.replace(day=1))
        end = _day(request, "to", today)
        if start > end:
            raise ValidationError({"to": "The end date is before the start date."})
        expenses = Expense.objects.filter(status=Expense.Status.RECORDED, spent_on__range=(start, end))
        payments = Payment.objects.filter(status=Payment.Status.COMPLETED, paid_on__range=(start, end))
        received = payments.aggregate(total=Sum("amount"))["total"] or 0
        spent = expenses.aggregate(total=Sum("amount"))["total"] or 0
        by_category = [
            {"category": row["category"], "label": row["category__name"], "total": row["total"]}
            for row in expenses.values("category", "category__name").annotate(total=Sum("amount")).order_by("-total")
        ]
        by_mode = [
            {"mode": row["mode"], "label": Expense.Mode(row["mode"]).label, "total": row["total"]}
            for row in expenses.values("mode").annotate(total=Sum("amount")).order_by("mode")
        ]
        return Response({
            "from": start, "to": end, "fees_received": received, "spent": spent,
            "difference": received - spent, "by_category": by_category, "by_mode": by_mode,
        })
