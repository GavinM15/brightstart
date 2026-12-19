"""URL patterns for the learning app (mounted at the site root in config/urls.py).

Templates link to these by name, e.g. {% url 'learning:quiz' %}, so a path can
change here without breaking any links.
"""
from django.urls import path

from . import views

app_name = "learning"  # namespace: names are used as "learning:<name>"

urlpatterns = [
    path("", views.screens, name="screens"),  # dev index of every screen

    # Storyboard 1: student
    path("login/", views.login_page, name="login"),
    path("subjects/", views.subjects, name="subjects"),
    path("quiz/", views.quiz, name="quiz"),
    path("quiz/retry/", views.quiz_retry, name="quiz_retry"),
    path("tutor/", views.tutor, name="tutor"),

    # Storyboard 2: teacher / parent
    path("teacher/review/", views.teacher_review, name="teacher_review"),
    path("teacher/report/", views.teacher_report, name="teacher_report"),
    path("parent/report/", views.parent_report, name="parent_report"),

    # HTMX endpoints (POST only, return a partial template)
    path("login/submit/", views.login_submit, name="login_submit"),
    path("quiz/check/", views.quiz_check, name="quiz_check"),
    path("quiz/retry/check/", views.quiz_retry_check, name="quiz_retry_check"),
    path("tutor/reply/", views.tutor_reply, name="tutor_reply"),
    path("teacher/report/save/", views.report_save, name="report_save"),
]
