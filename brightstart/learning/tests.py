from django.test import TestCase
from django.urls import reverse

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

# Bug fix complete
class HtmxEndpointTests(TestCase):
    def setUp(self):
        # Enforce CSRF like a real browser would.
        self.client = self.client_class(enforce_csrf_checks=True)
    
    def _csrf_token(self):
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

class LearningModelTests(TestCase):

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
