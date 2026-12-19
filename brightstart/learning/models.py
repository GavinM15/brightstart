"""
Learning content and quiz results.

Content hierarchy, from the top down:

    Subject  ->  Lesson  ->  Quiz  ->  Question  ->  AnswerChoice

A student's work on a quiz is stored separately from the content itself:

    QuizAttempt (one student, one quiz)  ->  Response (one per question answered)

Keeping attempts separate means a quiz can be taken many times, by many
students, without ever changing the quiz.
"""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Sum


class Subject(models.Model):
    """A top-level area of study, such as Math or Reading."""

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Lesson(models.Model):
    """One unit of instruction within a subject."""

    title = models.CharField(max_length=200)
    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,  # deleting a subject deletes its lessons
        related_name="lessons",    # subject.lessons.all()
    )
    content = models.TextField()
    # How the lesson teaches, e.g. "Worked Examples" or "Visual". The tutor
    # can use this to pick a different approach when a student is stuck.
    instructional_method = models.CharField(max_length=100)

    def __str__(self):
        return self.title


class Quiz(models.Model):
    """A set of questions that checks understanding of one lesson."""

    lesson = models.ForeignKey(
        Lesson, on_delete=models.CASCADE,
        related_name="quizzes",    # lesson.quizzes.all()
    )
    title = models.CharField(max_length=200)

    def total_points(self):
        """Return the points available across every question in this quiz.

        Summed in the database (one query) rather than by loading each
        question into Python. A quiz with no questions is worth 0 points.
        """
        return self.questions.aggregate(total=Sum("points"))["total"] or 0

    def __str__(self):
        return self.title


class Question(models.Model):
    """A single multiple-choice question in a quiz."""

    quiz = models.ForeignKey(
        Quiz, on_delete=models.CASCADE,
        related_name="questions",  # quiz.questions.all()
    )
    text = models.TextField()
    points = models.PositiveIntegerField(default=1)  # weight toward the quiz score

    def check_answer(self, answer):
        """Return True if ``answer`` (an AnswerChoice) is a correct choice for
        *this* question. A correct choice from a different question is wrong."""
        return answer.question_id == self.pk and answer.is_correct

    def __str__(self):
        return self.text


class AnswerChoice(models.Model):
    """One of the options a student can pick for a question."""

    question = models.ForeignKey(
        Question, on_delete=models.CASCADE,
        related_name="answers",    # question.answers.all()
    )
    text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return self.text


class QuizAttempt(models.Model):
    """One student's sitting of one quiz. Holds the student's Responses."""

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
    )
    quiz = models.ForeignKey(
        Quiz, on_delete=models.CASCADE,
    )
    started_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student} - {self.quiz} ({self.started_at:%Y-%m-%d})"

    def calculate_score(self):
        """Return the score as a percentage (0-100, two decimal places).

        Each correct response earns its question's points; the total is out of
        every question in the quiz, so unanswered questions count as wrong.
        """
        total = self.quiz.total_points()

        if total == 0:
            # Avoid dividing by zero for a quiz with no questions.
            return 0.0

        # select_related loads each response's question and chosen answer in
        # the same query. Without it, every response would cost two extra
        # queries (one for .question, one for .selected_answer).
        responses = self.responses.select_related("question", "selected_answer")
        earned = sum(
            response.question.points
            for response in responses
            if response.is_correct()
        )

        return round(earned / total * 100, 2)


class Response(models.Model):
    """A student's answer to one question within one attempt."""

    attempt = models.ForeignKey(
        QuizAttempt, on_delete=models.CASCADE,
        related_name="responses",  # attempt.responses.all()
    )
    question = models.ForeignKey(
        Question, on_delete=models.CASCADE,
    )
    selected_answer = models.ForeignKey(
        AnswerChoice, on_delete=models.CASCADE,
    )
    # The student's self-reported confidence before checking, from
    # 1 (not sure yet) to 5 (I've got this).
    confidence = models.PositiveIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5),
        ]
    )

    class Meta:
        # A student answers each question at most once per attempt.
        unique_together = ("attempt", "question")

    def __str__(self):
        return f"{self.attempt}: Q{self.question_id} -> {self.selected_answer}"

    def clean(self):
        """Check that the attempt, question and chosen answer all line up.

        Django calls clean() even when a required field is missing (that
        error is reported separately by clean_fields()), so each check first
        makes sure the related objects it needs are set. Reading
        ``self.question`` while it is unset would raise RelatedObjectDoesNotExist
        instead of a friendly validation error.
        """
        if self.question_id is None:
            return

        if self.attempt_id is not None and self.question.quiz_id != self.attempt.quiz_id:
            raise ValidationError("Question belongs to another quiz.")

        if self.selected_answer_id is not None and self.selected_answer.question_id != self.question_id:
            raise ValidationError("AnswerChoice belongs to another question.")

    def save(self, *args, **kwargs):
        # Always validate, so a mismatched question/answer can never be stored,
        # even from code that calls Response.objects.create() directly.
        self.full_clean()
        super().save(*args, **kwargs)

    def is_correct(self):
        """Return True if the chosen answer is correct for this question."""
        return self.question.check_answer(self.selected_answer)
