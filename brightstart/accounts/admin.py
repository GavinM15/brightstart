"""Admin pages for accounts (available at /admin/)."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import ParentStudent, School, StudentInterest, User


@admin.register(User)
class BrightStartUserAdmin(UserAdmin):
    """Django's standard user admin (passwords, permissions, ...) plus a
    "BrightStart" section for our extra fields."""

    list_display = ["username", "email", "role", "school", "grade_level", "is_staff"]
    list_filter = ["role", "school", "is_staff", "is_active"]
    # Edit page for an existing user.
    fieldsets = UserAdmin.fieldsets + (
        ("BrightStart", {"fields": ["role", "school", "grade_level"]}),
    )
    # "Add user" page.
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("BrightStart", {"fields": ["role", "school", "grade_level"]}),
    )


@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ["name", "join_code", "created_at"]


admin.site.register(ParentStudent)
admin.site.register(StudentInterest)
