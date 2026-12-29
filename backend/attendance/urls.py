from django.urls import include, path
from rest_framework.routers import SimpleRouter

from . import views

router = SimpleRouter()
router.register("leave", views.LeaveViewSet, basename="leave")

urlpatterns = [
    path("", include(router.urls)),
    path("sheet/", views.SheetView.as_view(), name="attendance-sheet"),
    path("month/", views.MonthSummaryView.as_view(), name="attendance-month"),
]
