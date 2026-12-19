"""Admin pages for progress reports (available at /admin/)."""
from django.contrib import admin

from .models import ProgressReport


@admin.register(ProgressReport)
class ProgressReportAdmin(admin.ModelAdmin):
    list_display = ["student", "tutor", "start_date", "end_date", "created_at"]
