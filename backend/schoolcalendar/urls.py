from rest_framework.routers import DefaultRouter

from . import views

router = DefaultRouter()
router.register("", views.CalendarViewSet, basename="calendar")

urlpatterns = router.urls
