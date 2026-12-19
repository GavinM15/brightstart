"""
AI Tutor (owner: Robert Vander Pyl).

Realizes UC-10 (Student interacts with the AI Tutor) from the Sprint 4
class diagram: TutorSession, TutorMessage, TutorOutcome and the AITutor
service. The Learning Barrier Engine (UC-11) is not part of this file.

Question and the user model belong to other apps (learning, accounts), so
they are referenced by name instead of being redefined here.
"""

from django.conf import settings
from django.db import models
from django.utils import timezone


class TutorSession(models.Model):
    """One help conversation about one missed question."""

    class Status(models.TextChoices):
        OPEN = "open", "Open"
        ENDED = "ended", "Ended"

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tutor_sessions",
    )

    question = models.ForeignKey(
        "learning.Question",
        on_delete=models.CASCADE,
        related_name="tutor_sessions",
    )
    student_answer = models.CharField(max_length=255, blank=True)  # the wrong answer they gave
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.OPEN)
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)  # set by end()

    def __str__(self):
        return f"Session {self.pk} ({self.status})"

    def is_open(self):
        return self.status == self.Status.OPEN

    def add_message(self, sender, content):
        """Store one message in this session and return it."""
        return TutorMessage.objects.create(session=self, sender=sender, content=content)

    def turn_count(self):
        """Number of messages the student has sent in this session."""
        return self.messages.filter(sender=TutorMessage.Sender.STUDENT).count()

    def end(self):
        """Close the session. Calling it again keeps the original end time."""
        if not self.is_open():
            return
        self.status = self.Status.ENDED
        self.ended_at = timezone.now()
        self.save(update_fields=["status", "ended_at"])


class TutorMessage(models.Model):
    """One message sent by the student, the tutor or the system."""

    class Sender(models.TextChoices):
        STUDENT = "student", "Student"
        TUTOR = "tutor", "Tutor"
        SYSTEM = "system", "System"

    session = models.ForeignKey(TutorSession, on_delete=models.CASCADE, related_name="messages")
    sender = models.CharField(max_length=10, choices=Sender.choices)
    content = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Show the conversation in the order it happened. id breaks ties
        # between messages saved within the same clock tick.
        ordering = ["sent_at", "id"]

    def __str__(self):
        return f"{self.sender}: {self.content[:40]}"  # first 40 characters


class TutorOutcome(models.Model):
    """The recorded result of a session (or of declining help).

    One per session at most (OneToOneField), so it is written exactly once,
    when the session ends.
    """

    session = models.OneToOneField(TutorSession, on_delete=models.CASCADE, related_name="outcome")
    approach_used = models.CharField(max_length=100, blank=True)
    turn_count = models.PositiveSmallIntegerField(default=0)
    # True/False once the student retries the question; None if they haven't yet.
    retry_correct = models.BooleanField(null=True, blank=True)
    help_declined = models.BooleanField(default=False)
    recorded_at = models.DateTimeField(auto_now_add=True)

    @classmethod
    def record(cls, session, approach_used="", retry_correct=None, help_declined=False):
        """Create the outcome for a session using its current turn count."""
        return cls.objects.create(
            session=session,
            approach_used=approach_used,
            turn_count=session.turn_count(),
            retry_correct=retry_correct,
            help_declined=help_declined,
        )


class SessionEndedError(Exception):
    """Raised when someone tries to use a tutor session that has already ended."""


class AITutor:
    """The AI Tutor service. A plain class, not a database model.

    It drives a TutorSession from start to finish:
    start_session() -> reply() as many times as needed -> finish() or decline_help().
    """

    FRIENDLY_ERROR = "Sorry, I could not help just now. Please try again."

    def __init__(self, available=True):
        # Tests pass available=False to simulate the AI service being down.
        self.available = available

    def is_available(self):
        # TODO: check whether the AI service is up
        return self.available

    def start_session(self, student, question, student_answer=""):
        """Open a session and send the guiding question."""
        session = TutorSession.objects.create(
            student=student, question=question, student_answer=student_answer
        )
        self.ask_guiding_question(session)
        return session

    def ask_guiding_question(self, session, prompt="What step did you try first?"):
        """Open with a question about the student's thinking, not a hint."""
        return session.add_message(TutorMessage.Sender.TUTOR, prompt)

    def reply(self, session, student_text):
        """Store the student's message and return the tutor's answer.

        If the AI service is down, the student gets a friendly SYSTEM message
        instead of an error page. Raises SessionEndedError if the session is over.
        """
        self._require_open(session)
        session.add_message(TutorMessage.Sender.STUDENT, student_text)
        if not self.is_available():
            return session.add_message(TutorMessage.Sender.SYSTEM, self.FRIENDLY_ERROR)
        # TODO: call the real AI service. Give one hint or step, and make sure the returned text never contains the answer

        return session.add_message(TutorMessage.Sender.TUTOR, "Try the first step on its own.")

    def finish(self, session, approach_used="", retry_correct=None):
        """End the session and record the outcome.

        Raises SessionEndedError if the session already ended: its outcome is
        already recorded, and a second one would break the one-outcome rule.
        """
        self._require_open(session)
        session.end()
        return TutorOutcome.record(session, approach_used, retry_correct)

    def decline_help(self, session):
        """The student chose the option to decline help."""
        self._require_open(session)
        session.end()
        return TutorOutcome.record(session, help_declined=True)

    @staticmethod
    def _require_open(session):
        if not session.is_open():
            raise SessionEndedError(f"Tutor session {session.pk} has already ended.")
