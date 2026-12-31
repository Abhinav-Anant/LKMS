from django.urls import path

from . import views

urlpatterns = [
    path("children/", views.children, name="parent-children"),
    path("children/<int:pk>/attendance/", views.child_attendance, name="parent-child-attendance"),
    path("children/<int:pk>/fees/", views.child_fees, name="parent-child-fees"),
    path("children/<int:pk>/receipts/<int:payment_id>/", views.child_receipt, name="parent-child-receipt"),
    path("children/<int:pk>/marks/", views.child_marks, name="parent-child-marks"),
    path("children/<int:pk>/timetable/", views.child_timetable, name="parent-child-timetable"),
    path("children/<int:pk>/report-cards/", views.child_report_cards, name="parent-child-report-cards"),
    path("children/<int:pk>/report-cards/<int:term_id>/", views.child_report_card, name="parent-child-report-card"),
    path("children/<int:pk>/homework/", views.child_homework, name="parent-child-homework"),
    path("children/<int:pk>/homework/seen/", views.child_homework_seen, name="parent-child-homework-seen"),
    path("children/<int:pk>/homework/<int:post_id>/message/", views.child_homework_message,
         name="parent-child-homework-message"),
    path("children/<int:pk>/homework/<int:post_id>/attachments/<int:attachment_id>/", views.child_homework_file,
         name="parent-child-homework-file"),
    path("children/<int:pk>/leave/", views.child_leave, name="parent-child-leave"),
    path("children/<int:pk>/leave/<int:leave_id>/cancel/", views.child_leave_cancel, name="parent-child-leave-cancel"),
    path("calendar/", views.school_calendar, name="parent-calendar"),
    path("notices/", views.notices, name="parent-notices"),
    path("whatsapp/", views.whatsapp_alerts, name="parent-whatsapp"),
]
