from django.contrib import admin

from .models import AnswerChoice, Lesson, Question, Quiz, QuizAttempt, Response, Subject


class AnswerChoiceInline(admin.TabularInline):
    model = AnswerChoice
    extra = 0


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ["text", "quiz", "points"]
    inlines = [AnswerChoiceInline]


class ResponseInline(admin.TabularInline):
    model = Response
    extra = 0


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ["student", "quiz", "started_at"]
    inlines = [ResponseInline]


admin.site.register([Subject, Lesson, Quiz])
