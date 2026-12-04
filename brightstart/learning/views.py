"""Views for the BrightStart learning app.

Right now these just render the Sprint 3 prototype screens. There is no
database or real logic yet; each HTMX endpoint returns a fixed fragment,
exactly like the static prototype did. Replace the bodies with real logic
(check the answer, call the AI tutor, save the report) as features get built.
"""

from django.shortcuts import render
from django.views.decorators.http import require_POST


# --- Full pages -------------------------------------------------------------

def screens(request):
    """Dev launcher listing every storyboard screen."""
    return render(request, "learning/screens.html")


# Storyboard 1: student gets help on a missed question
def login(request):
    return render(request, "learning/login.html")


def subjects(request):
    return render(request, "learning/subjects.html")


def quiz(request):
    return render(request, "learning/quiz.html")


def tutor(request):
    return render(request, "learning/tutor.html")


def quiz_retry(request):
    return render(request, "learning/quiz_retry.html")


# Storyboard 2: teacher reviews progress and shares a report
def teacher_review(request):
    return render(request, "learning/teacher_review.html")


def teacher_report(request):
    return render(request, "learning/teacher_report.html")


def parent_report(request):
    return render(request, "learning/parent_report.html")


# --- HTMX fragments (hx-post targets) ----------------------------------------

@require_POST
def login_submit(request):
    # TODO: authenticate request.POST["email"] / ["password"].
    return render(request, "partials/login_error.html")


@require_POST
def quiz_check(request):
    # TODO: grade request.POST["answer"]; record request.POST["confidence"].
    return render(request, "partials/quiz_notquite.html")


@require_POST
def quiz_retry_check(request):
    return render(request, "partials/quiz_correct.html")


@require_POST
def tutor_reply(request):
    # TODO: send request.POST.get("msg") to the AI tutor and return its hint.
    return render(request, "partials/tutor_reply.html")


@require_POST
def report_save(request):
    # TODO: save the report; email the parent when request.POST["action"] == "email".
    return render(request, "partials/report_saved.html")
