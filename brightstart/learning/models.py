from django.db import models

# Create your models here.
from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError

class Subject(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Lesson(models.Model):
    title = models.CharField(max_length=200)
    subject = models.ForeignKey(
    Subject,
    on_delete=models.CASCADE,
    related_name="lessons"
)
    content = models.TextField()
    instructional_method = models.CharField(max_length=100)

    def __str__(self):
        return self.title


class Quiz(models.Model):
    lesson = models.ForeignKey(
        Lesson, on_delete=models.CASCADE,
        related_name="quizzes"
    )
    title = models.CharField(max_length=200)

    def total_points(self):
        return sum(q.points for q in self.questions.all())

    def __str__(self):
        return self.title


class Question(models.Model):
    quiz = models.ForeignKey(
        Quiz, on_delete=models.CASCADE,
        related_name="questions"
    )
    text = models.TextField()
    points = models.PositiveIntegerField(default=1)

    def check_answer(self, answer):
        return answer.question_id == self.pk and answer.is_correct

    def __str__(self):
        return self.text


class AnswerChoice(models.Model):
    question = models.ForeignKey(
        Question, on_delete=models.CASCADE,
        related_name="answers"
    )
    text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return self.text


class QuizAttempt(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    quiz = models.ForeignKey(
        Quiz, on_delete=models.CASCADE
    )
    started_at = models.DateTimeField(auto_now_add=True)

    def calculate_score(self):
        total = self.quiz.total_points()

        if total == 0:
            return 0.0

        earned = sum(
            response.question.points
            for response in self.responses.all()
            if response.is_correct()
        )

        return round(earned / total * 100, 2)


class Response(models.Model):
    attempt = models.ForeignKey(
        QuizAttempt, on_delete=models.CASCADE,
        related_name="responses"
    )
    question = models.ForeignKey(
        Question, on_delete=models.CASCADE
    )
    selected_answer = models.ForeignKey(
        AnswerChoice, on_delete=models.CASCADE
    )
    confidence = models.PositiveIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5)
        ]
    )

    class Meta:
        unique_together = ("attempt", "question")

    def clean(self):
        if self.question.quiz_id != self.attempt.quiz_id:
            raise ValidationError("Question belongs to another quiz.")

        if self.selected_answer.question_id != self.question_id:
            raise ValidationError("AnswerChoice belongs to another question.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def is_correct(self):
        return self.question.check_answer(self.selected_answer)
