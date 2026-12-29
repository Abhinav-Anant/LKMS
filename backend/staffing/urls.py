from django.urls import path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("members", views.MemberViewSet, basename="staff-member")
router.register("leave-types", views.LeaveTypeViewSet, basename="leave-type")
router.register("leave", views.LeaveViewSet, basename="leave")

urlpatterns = [
    path("register/", views.RegisterView.as_view(), name="staff-register"),
    path("month/", views.MonthView.as_view(), name="staff-month"),
    path("substitutes/", views.SubstituteView.as_view(), name="substitutes"),
    path("my-covers/", views.MyCoversView.as_view(), name="my-covers"),
] + router.urls
