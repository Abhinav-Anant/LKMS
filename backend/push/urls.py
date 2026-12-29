from django.urls import path

from . import views

urlpatterns = [
    path("app/manifest.webmanifest", views.manifest, name="app-manifest"),
    path("app/icon-<int:size>.png", views.icon, name="app-icon"),
    path("parent/push/", views.subscriptions, name="parent-push"),
]
