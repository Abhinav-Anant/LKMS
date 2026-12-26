from django.urls import path
from rest_framework.routers import DefaultRouter

from . import promotion_views, views

router = DefaultRouter()
router.register("sessions", views.AcademicSessionViewSet, basename="session")
router.register("classes", views.SchoolClassViewSet, basename="class")
router.register("sections", views.SectionViewSet, basename="section")
router.register("subjects", views.SubjectViewSet, basename="subject")
router.register("teaching-assignments", views.TeachingAssignmentViewSet, basename="teaching-assignment")
router.register("periods", views.PeriodSlotViewSet, basename="period")
router.register("timetable", views.TimetableEntryViewSet, basename="timetable")

urlpatterns = [
    path("admission-options/", views.admission_options, name="admission-options"),
    path("my-sections/", views.my_sections, name="my-sections"),
    path("promotion/", promotion_views.PromotionView.as_view(), name="promotion"),
    path("promotion/undo/", promotion_views.UndoPromotionView.as_view(), name="promotion-undo"),
    path("promotion/copy-sections/", promotion_views.CopySectionsView.as_view(), name="promotion-copy-sections"),
    path("my-timetable/", views.my_timetable, name="my-timetable"),
] + router.urls
