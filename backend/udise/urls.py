from django.urls import path

from . import views

urlpatterns = [
    path("students/<int:student_id>/", views.ProfileView.as_view()),
    path("students/<int:student_id>/consent/", views.ConsentView.as_view()),
    path("consent-forms/", views.ConsentFormView.as_view()),
    path("export/", views.ExportView.as_view()),
]
