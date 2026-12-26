from django.urls import path
from rest_framework.routers import DefaultRouter

from . import records, views

router = DefaultRouter()
router.register("tc", views.TransferCertificateViewSet, basename="tc")
router.register("bonafide", records.BonafideViewSet, basename="bonafide")

urlpatterns = [
    path("id-cards/", records.IdCardsView.as_view()),
    path("admission-register/", records.RegisterView.as_view()),
    *router.urls,
]
