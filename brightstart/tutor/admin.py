"""Admin pages for the AI tutor (available at /admin/)."""
from django.contrib import admin

from .models import TutorMessage, TutorOutcome, TutorSession


class TutorMessageInline(admin.TabularInline):
    """Show the whole conversation on the session's page."""
    model = TutorMessage
    extra = 0


@admin.register(TutorSession)
class TutorSessionAdmin(admin.ModelAdmin):
    list_display = ["id", "student", "question", "status", "started_at"]
    list_filter = ["status"]
    inlines = [TutorMessageInline]


admin.site.register(TutorOutcome)
