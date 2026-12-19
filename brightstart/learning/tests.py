"""Tests for the learning app: every screen renders, every HTMX endpoint
returns its fragment, CSRF is enforced, and quiz scoring is correct."""
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse


# URL names of every full page (see learning/urls.py).
PAGES = [
    "screens", "login", "subjects", "quiz", "quiz_retry", "tutor",
    "teacher_review", "teacher_report", "parent_report",
]

# HTMX endpoint -> text that must appear in the fragment it returns
FRAGMENTS = {
    "login_submit": "don't match",
    "quiz_check": "Not quite!",
    "quiz_retry_check": "Correct!",
    "tutor_reply": "Hint 2",
    "report_save": "Report saved",
}


class PageTests(TestCase):
    """Every screen renders and loads the shared CSS, HTMX and CSRF header."""

    def test_every_page_renders_with_css_and_htmx(self):
        for name in PAGES:
            with self.subTest(page=name):
                resp = self.client.get(reverse(f"learning:{name}"))
                self.assertEqual(resp.status_code, 200)
                self.assertContains(resp, "/static/css/brightstart.css")
                self.assertContains(resp, "htmx.org")
                self.assertContains(resp, "X-CSRFToken")
                # No leftover prototype links like href="quiz.html"
                self.assertNotRegex(resp.content.decode(), r'(href|hx-get|hx-post)="[\w/-]+\.html"')

class HtmxEndpointTests(TestCase):
    """The hx-post endpoints: POST only, CSRF required, fragments not full pages."""

    def setUp(self):
        # Enforce CSRF like a real browser would. (Django's test client skips
        # CSRF checks by default, which would hide a missing token.)
        self.client = self.client_class(enforce_csrf_checks=True)

    def _csrf_token(self):
        """Load any page so Django sets the CSRF cookie, then return its value."""
        self.client.get(reverse("learning:login"))
        return self.client.cookies["csrftoken"].value

    def test_fragments_return_expected_content(self):
        token = self._csrf_token()
        for name, text in FRAGMENTS.items():
            with self.subTest(endpoint=name):
                resp = self.client.post(
                    reverse(f"learning:{name}"),
                    HTTP_HX_REQUEST="true",
                    HTTP_X_CSRFTOKEN=token,
                )
                self.assertEqual(resp.status_code, 200)
                self.assertContains(resp, text)
                self.assertNotContains(resp, "<html")  # fragment, not a full page

    def test_fragments_reject_get(self):
        for name in FRAGMENTS:
            with self.subTest(endpoint=name):
                self.assertEqual(self.client.get(reverse(f"learning:{name}")).status_code, 405)

    def test_post_without_csrf_token_is_rejected(self):
        resp = self.client.post(reverse("learning:quiz_check"))
        self.assertEqual(resp.status_code, 403)

    def test_login_without_csrf_token_is_rejected(self):
        resp = self.client.post(reverse("learning:login_submit"))
        self.assertEqual(resp.status_code, 403)

    def test_report_save_only_mentions_email_when_emailing(self):
        # Regression: "Save" used to say the report had been emailed too.
        token = self._csrf_token()
        url = reverse("learning:report_save")
        saved = self.client.post(url, {"action": "save"}, HTTP_X_CSRFTOKEN=token)
        self.assertContains(saved, "Report saved.")
        self.assertNotContains(saved, "emailed")
        emailed = self.client.post(url, {"action": "email"}, HTTP_X_CSRFTOKEN=token)
        self.assertContains(emailed, "emailed to Ava's parent")


class LearningModelTests(TestCase):
    """Quiz scoring and Response validation."""

    def _make_quiz(self):
        """Build a quiz with two questions (1 point and 3 points), each with
        one right and one wrong answer, plus an attempt by a student."""
        from django.contrib.auth import get_user_model
        from .models import AnswerChoice, Lesson, Question, Quiz, QuizAttempt, Subject

        student = get_user_model().objects.create_user(username="sam")
        subject = Subject.objects.create(name="Mathematics")
        lesson = Lesson.objects.create(title="Fractions", subject=subject,
                                       content="Adding fractions", instructional_method="Visual")
        quiz = Quiz.objects.create(lesson=lesson, title="Fractions Quiz")
        questions = []
        for text, points in (("1/2 + 1/4?", 1), ("1/3 + 1/3?", 3)):
            q = Question.objects.create(quiz=quiz, text=text, points=points)
            q.right = AnswerChoice.objects.create(question=q, text="right", is_correct=True)
            q.wrong = AnswerChoice.objects.create(question=q, text="wrong")
            questions.append(q)
        attempt = QuizAttempt.objects.create(student=student, quiz=quiz)
        return quiz, questions, attempt

    def test_score_is_weighted_by_points_and_counts_unanswered_as_wrong(self):
        from .models import Response
        quiz, (q1, q2), attempt = self._make_quiz()
        self.assertEqual(quiz.total_points(), 4)
        Response.objects.create(attempt=attempt, question=q2, selected_answer=q2.right, confidence=3)
        self.assertEqual(attempt.calculate_score(), 75.0)  # 3 of 4 points; q1 unanswered
        Response.objects.create(attempt=attempt, question=q1, selected_answer=q1.wrong, confidence=3)
        self.assertEqual(attempt.calculate_score(), 75.0)

    def test_calculate_score_uses_a_fixed_number_of_queries(self):
        # Regression: each response used to trigger extra queries for its
        # question and chosen answer. Now it's 1 for the total + 1 for responses.
        from .models import Response
        _, (q1, q2), attempt = self._make_quiz()
        for q in (q1, q2):
            Response.objects.create(attempt=attempt, question=q, selected_answer=q.right, confidence=5)
        attempt = type(attempt).objects.get(pk=attempt.pk)  # fresh object, nothing cached
        attempt.quiz  # load the quiz up front so only scoring queries are counted
        with self.assertNumQueries(2):
            self.assertEqual(attempt.calculate_score(), 100.0)

    def test_empty_quiz_scores_zero(self):
        from .models import Quiz, QuizAttempt
        quiz, _, attempt = self._make_quiz()
        empty = Quiz.objects.create(lesson=quiz.lesson, title="Empty")
        self.assertEqual(empty.total_points(), 0)
        self.assertEqual(QuizAttempt.objects.create(student=attempt.student, quiz=empty).calculate_score(), 0.0)

    def test_response_rejects_answer_from_another_question(self):
        from .models import Response
        _, (q1, q2), attempt = self._make_quiz()
        with self.assertRaises(ValidationError):
            Response.objects.create(attempt=attempt, question=q1, selected_answer=q2.right, confidence=3)

    def test_response_missing_question_gives_validation_error(self):
        # Regression: clean() used to read self.question while it was unset and
        # crash with RelatedObjectDoesNotExist instead of a ValidationError.
        from .models import Response
        _, (q1, _q2), attempt = self._make_quiz()
        with self.assertRaises(ValidationError) as ctx:
            Response(attempt=attempt, selected_answer=q1.right, confidence=3).full_clean()
        self.assertIn("question", ctx.exception.message_dict)

    def test_quiz_scoring(self):
        from django.contrib.auth import get_user_model
        from .models import (
            Subject,Lesson, Quiz, Question, AnswerChoice,
            QuizAttempt, Response
        )

        student = get_user_model().objects.create_user(
            username="teststudent",
            email="student@example.com"
        )
        subject = Subject.objects.create(name="Mathematics")
        lesson = Lesson.objects.create(
            title="Basic Math",
           subject=subject,
            content="Introduction to addition",
            instructional_method="Worked Examples"
        )

        quiz = Quiz.objects.create(
            lesson=lesson,
            title="Addition Quiz"
        )

        question = Question.objects.create(
            quiz=quiz,
            text="What is 2 + 2?",
            points=1
        )

        answer = AnswerChoice.objects.create(
            question=question,
            text="4",
            is_correct=True
        )

        attempt = QuizAttempt.objects.create(
            student=student,
            quiz=quiz
        )

        Response.objects.create(
            attempt=attempt,
            question=question,
            selected_answer=answer,
            confidence=5
        )

        self.assertEqual(attempt.calculate_score(), 100.0)
