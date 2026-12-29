from django.urls import path
from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("seats", views.SeatViewSet, basename="rte-seat")
router.register("claims", views.ClaimViewSet, basename="rte-claim")

urlpatterns = [
    path("summary/", views.SummaryView.as_view()),
    path("export/", views.ExportView.as_view()),
    path("rate/", views.RateView.as_view()),
    *router.urls,
]
