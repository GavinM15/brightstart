"""Admin pages for learning content and quiz results (available at /admin/)."""
from django.contrib import admin

from .models import AnswerChoice, Lesson, Question, Quiz, QuizAttempt, Response, Subject


class AnswerChoiceInline(admin.TabularInline):
    """Edit a question's answer choices on the question's own page."""
    model = AnswerChoice
    extra = 0  # don't show blank rows unless the user clicks "Add another"


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ["text", "quiz", "points"]
    inlines = [AnswerChoiceInline]


class ResponseInline(admin.TabularInline):
    """Show a student's responses on the attempt's page."""
    model = Response
    extra = 0


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ["student", "quiz", "started_at"]
    inlines = [ResponseInline]


# Models that are fine with Django's default admin page.
admin.site.register([Subject, Lesson, Quiz])
