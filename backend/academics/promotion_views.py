from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from core.errors import as_api_errors
from core.permissions import Can

from . import promotion
from .models import AcademicSession, Section


class _Pair(serializers.Serializer):
    section = serializers.PrimaryKeyRelatedField(queryset=Section.objects.select_related("session", "school_class"))
    to_session = serializers.PrimaryKeyRelatedField(queryset=AcademicSession.objects.all())


class PromotionRowSerializer(serializers.Serializer):
    student = serializers.IntegerField()
    decision = serializers.ChoiceField(choices=[
        (promotion.PROMOTE, "Promote"), (promotion.DETAIN, "Detain"), (promotion.PASS_OUT, "Pass out")])
    section = serializers.PrimaryKeyRelatedField(
        queryset=Section.objects.all(), required=False, allow_null=True, help_text="Section in the new session")


class PromoteSerializer(_Pair):
    assign_roll_numbers = serializers.BooleanField(default=True)
    rows = PromotionRowSerializer(many=True, allow_empty=False)


class UndoPromotionSerializer(_Pair):
    student = serializers.IntegerField()


class CopySectionsSerializer(serializers.Serializer):
    from_session = serializers.PrimaryKeyRelatedField(queryset=AcademicSession.objects.all())
    to_session = serializers.PrimaryKeyRelatedField(queryset=AcademicSession.objects.all())


class TargetSectionSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    label = serializers.CharField()
    name = serializers.CharField()
    capacity = serializers.IntegerField()
    strength = serializers.IntegerField()


class PromotionStudentSerializer(serializers.Serializer):
    student = serializers.IntegerField()
    name = serializers.CharField()
    admission_number = serializers.CharField()
    roll_number = serializers.IntegerField(allow_null=True)
    status = serializers.CharField()
    status_label = serializers.CharField()
    new_section = serializers.CharField()
    new_roll_number = serializers.IntegerField(allow_null=True)
    can_move = serializers.BooleanField()
    percent = serializers.DecimalField(max_digits=5, decimal_places=2, allow_null=True)
    result = serializers.CharField()


class PromotionOverviewSerializer(serializers.Serializer):
    section_label = serializers.CharField()
    next_class = serializers.CharField(allow_null=True)
    promote_sections = TargetSectionSerializer(many=True)
    detain_sections = TargetSectionSerializer(many=True)
    pass_out_problem = serializers.CharField()
    result_term = serializers.CharField()
    students = PromotionStudentSerializer(many=True)


class _PromotionBase(APIView):
    permission_classes = [IsAuthenticated, Can("academics.manage")]

    def validated(self, serializer_class, data):
        serializer = serializer_class(data=data)
        serializer.is_valid(raise_exception=True)
        return serializer.validated_data


class PromotionView(_PromotionBase):
    """Year-end promotion of one section into a later session."""

    @extend_schema(parameters=[OpenApiParameter("section", OpenApiTypes.INT, required=True),
                               OpenApiParameter("to_session", OpenApiTypes.INT, required=True)],
                   responses=PromotionOverviewSerializer)
    def get(self, request):
        data = self.validated(_Pair, request.query_params)
        with as_api_errors():
            overview = promotion.overview(data["section"], data["to_session"])
        return Response(PromotionOverviewSerializer(overview).data)

    @extend_schema(request=PromoteSerializer, responses=inline_serializer("PromotionResult", {
        "promote": serializers.IntegerField(), "detain": serializers.IntegerField(), "pass_out": serializers.IntegerField(),
    }))
    def post(self, request):
        data = self.validated(PromoteSerializer, request.data)
        with as_api_errors():
            return Response(promotion.promote(
                request, data["section"], data["to_session"], data["rows"], data["assign_roll_numbers"]))


class UndoPromotionView(_PromotionBase):
    @extend_schema(request=UndoPromotionSerializer, responses={204: None})
    def post(self, request):
        data = self.validated(UndoPromotionSerializer, request.data)
        with as_api_errors():
            promotion.undo(request, data["section"], data["to_session"], data["student"])
        return Response(status=204)


class CopySectionsView(_PromotionBase):
    @extend_schema(request=CopySectionsSerializer, responses=inline_serializer("CopySectionsResult", {
        "created": serializers.IntegerField()}))
    def post(self, request):
        data = self.validated(CopySectionsSerializer, request.data)
        with as_api_errors():
            return Response({"created": promotion.copy_sections(request, data["from_session"], data["to_session"])})
