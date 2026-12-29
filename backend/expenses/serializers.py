from decimal import Decimal

from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils import timezone
from rest_framework import serializers

from core.storage import validate_upload

from .models import Expense, ExpenseCategory


class ExpenseCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ExpenseCategory
        fields = ["id", "name", "is_active"]

    def validate_name(self, name):
        others = ExpenseCategory.objects.filter(name__iexact=name)
        if self.instance:
            others = others.exclude(pk=self.instance.pk)
        if others.exists():
            raise serializers.ValidationError("A category with this name already exists.")
        return name


class ExpenseSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    mode_label = serializers.CharField(source="get_mode_display", read_only=True)
    recorded_by = serializers.StringRelatedField()
    cancelled_by = serializers.StringRelatedField()
    has_bill = serializers.SerializerMethodField()
    bill = serializers.FileField(write_only=True, required=False)
    amount = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=Decimal("0.01"))

    class Meta:
        model = Expense
        fields = [
            "id", "voucher_number", "spent_on", "category", "category_name", "amount", "mode", "mode_label",
            "paid_to", "description", "reference", "bill", "has_bill", "status", "recorded_by", "created_at",
            "cancelled_by", "cancelled_at", "cancel_reason",
        ]
        read_only_fields = ["voucher_number", "status", "created_at", "cancelled_at", "cancel_reason"]

    def get_has_bill(self, expense) -> bool:
        return bool(expense.bill)

    def validate_category(self, category):
        if not category.is_active:
            raise serializers.ValidationError("This category is no longer used. Choose another.")
        return category

    def validate_spent_on(self, day):
        if day > timezone.localdate():
            raise serializers.ValidationError("The date cannot be in the future.")
        return day

    def validate(self, attrs):
        if attrs["mode"] in (Expense.Mode.CHEQUE, Expense.Mode.BANK_TRANSFER) and not attrs.get("reference"):
            raise serializers.ValidationError({"reference": "Enter the cheque number or transaction reference."})
        bill = attrs.get("bill")
        if bill:
            try:
                _, attrs["bill_type"], _ = validate_upload(bill)
            except DjangoValidationError as exc:
                raise serializers.ValidationError({"bill": exc.messages}) from exc
        return attrs


class CancelExpenseSerializer(serializers.Serializer):
    reason = serializers.CharField(max_length=200)
