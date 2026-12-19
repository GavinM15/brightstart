"""Tests for the AI tutor service and its session/message/outcome models."""
from django.contrib.auth import get_user_model
from django.test import TestCase

from learning.models import Lesson, Question, Quiz, Subject

from .models import AITutor, SessionEndedError, TutorMessage, TutorSession


class AITutorTests(TestCase):
    def setUp(self):
        self.student = get_user_model().objects.create_user(username="sam")
        subject = Subject.objects.create(name="Mathematics")
        lesson = Lesson.objects.create(title="Fractions", subject=subject,
                                       content="Adding fractions", instructional_method="Visual")
        quiz = Quiz.objects.create(lesson=lesson, title="Fractions Quiz")
        self.question = Question.objects.create(quiz=quiz, text="What is 1/2 + 1/4?")

    def test_start_session_asks_a_guiding_question(self):
        session = AITutor().start_session(self.student, self.question, "2/6")
        self.assertEqual(session.status, TutorSession.Status.OPEN)
        first = session.messages.get()
        self.assertEqual(first.sender, TutorMessage.Sender.TUTOR)

    def test_reply_stores_both_messages_and_counts_student_turns(self):
        tutor = AITutor()
        session = tutor.start_session(self.student, self.question)
        reply = tutor.reply(session, "I added the bottoms")
        self.assertEqual(reply.sender, TutorMessage.Sender.TUTOR)
        self.assertEqual(session.messages.count(), 3)
        self.assertEqual(session.turn_count(), 1)

    def test_reply_when_unavailable_gives_friendly_error(self):
        tutor = AITutor(available=False)
        session = tutor.start_session(self.student, self.question)
        reply = tutor.reply(session, "help")
        self.assertEqual(reply.sender, TutorMessage.Sender.SYSTEM)
        self.assertEqual(reply.content, AITutor.FRIENDLY_ERROR)

    def test_finish_ends_session_and_records_outcome(self):
        tutor = AITutor()
        session = tutor.start_session(self.student, self.question)
        tutor.reply(session, "I added the bottoms")
        outcome = tutor.finish(session, approach_used="Visual model", retry_correct=True)
        session.refresh_from_db()
        self.assertEqual(session.status, TutorSession.Status.ENDED)
        self.assertIsNotNone(session.ended_at)
        self.assertEqual(outcome.turn_count, 1)
        self.assertTrue(outcome.retry_correct)

    def test_decline_help_records_declined_outcome(self):
        tutor = AITutor()
        session = tutor.start_session(self.student, self.question)
        outcome = tutor.decline_help(session)
        self.assertTrue(outcome.help_declined)
        self.assertEqual(session.status, TutorSession.Status.ENDED)

    def test_ended_session_rejects_more_activity(self):
        # Regression: replying after the end added messages to a closed session,
        # and finishing twice crashed with IntegrityError (one outcome per session).
        tutor = AITutor()
        session = tutor.start_session(self.student, self.question)
        tutor.finish(session)
        ended_at = session.ended_at
        for action in (lambda: tutor.reply(session, "more help?"),
                       lambda: tutor.finish(session),
                       lambda: tutor.decline_help(session)):
            with self.assertRaises(SessionEndedError):
                action()
        session.end()  # ending again is harmless and keeps the first end time
        self.assertEqual(session.ended_at, ended_at)
        self.assertEqual(session.messages.count(), 1)

    def test_messages_come_back_in_conversation_order(self):
        tutor = AITutor()
        session = tutor.start_session(self.student, self.question)
        tutor.reply(session, "first")
        tutor.reply(session, "second")
        senders = [m.content for m in session.messages.all() if m.sender == TutorMessage.Sender.STUDENT]
        self.assertEqual(senders, ["first", "second"])
