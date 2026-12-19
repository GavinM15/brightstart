"""Views for the BrightStart learning app.

Right now these just render the Sprint 3 prototype screens. There is no
database or real logic yet; each HTMX endpoint returns a fixed fragment,
exactly like the static prototype did. Replace the bodies with real logic
(check the answer, call the AI tutor, save the report) as features get built.

Two kinds of view live here:

* **Full pages** respond to normal GET requests and render a complete HTML
  page that extends ``base.html``.
* **HTMX fragments** respond only to POST (``@require_POST``; anything else
  gets 405 Method Not Allowed) and render a small snippet from
  ``templates/partials/``. HTMX swaps that snippet into the page that sent the
  request, so these templates must *not* extend ``base.html``.

CSRF: every hx-post includes the token automatically, via the ``hx-headers``
attribute on ``<body>`` in ``base.html``.
"""

from django.shortcuts import render
from django.views.decorators.http import require_POST


# --- Full pages -------------------------------------------------------------

def screens(request):
    """Dev launcher listing every storyboard screen."""
    return render(request, "learning/screens.html")


# Storyboard 1: student gets help on a missed question

# Named login_page (not login) so it never shadows django.contrib.auth.login,
# which login_submit will need to import once real authentication is added.
def login_page(request):
    """UC-02: the email + password sign-in form."""
    return render(request, "learning/login.html")


def subjects(request):
    """UC-01: the student's home screen; pick a subject and an activity."""
    return render(request, "learning/subjects.html")


def quiz(request):
    """UC-10: a quiz question. A wrong answer offers help from the tutor."""
    return render(request, "learning/quiz.html")


def tutor(request):
    """UC-10/UC-11: chat with the AI tutor, one hint at a time."""
    return render(request, "learning/tutor.html")


def quiz_retry(request):
    """UC-10: try the missed question again after help."""
    return render(request, "learning/quiz_retry.html")


# Storyboard 2: teacher reviews progress and shares a report

def teacher_review(request):
    """UC-03: a teacher's view of one student's skill gaps and score trend."""
    return render(request, "learning/teacher_review.html")


def teacher_report(request):
    """UC-04: build a progress report and save it or email it to the parent."""
    return render(request, "learning/teacher_report.html")


def parent_report(request):
    """UC-03/UC-04: the plain-language report a parent receives."""
    return render(request, "learning/parent_report.html")


# --- HTMX fragments (hx-post targets) ----------------------------------------

@require_POST
def login_submit(request):
    """Check the login form. Always shows the generic error for now.

    The error deliberately doesn't say *which* field was wrong, so it doesn't
    reveal whether an email address has an account.
    """
    # TODO: authenticate request.POST["email"] / ["password"].
    return render(request, "partials/login_error.html")


@require_POST
def quiz_check(request):
    """Grade a first try. Always answers "Not quite!" for now."""
    # TODO: grade request.POST["answer"]; record request.POST["confidence"].
    return render(request, "partials/quiz_notquite.html")


@require_POST
def quiz_retry_check(request):
    """Grade a retry. Always answers "Correct!" for now."""
    # TODO: grade request.POST["answer"] the same way as quiz_check.
    return render(request, "partials/quiz_correct.html")


@require_POST
def tutor_reply(request):
    """Send the student's message to the tutor and return the next hint."""
    # TODO: send request.POST.get("msg") to the AI tutor and return its hint.
    return render(request, "partials/tutor_reply.html")


@require_POST
def report_save(request):
    """Save a progress report, and email the parent if the teacher asked to.

    The form has two submit buttons, both named "action": "save" and "email".
    The confirmation must only mention email when the teacher chose "email".
    """
    # TODO: save the report; email the parent when request.POST["action"] == "email".
    emailed = request.POST.get("action") == "email"
    return render(request, "partials/report_saved.html", {"emailed": emailed})
