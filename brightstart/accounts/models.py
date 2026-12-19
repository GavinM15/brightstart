"""
Accounts (owner: Judah Fralic).

Realizes User, School, ParentStudent and StudentInterest from the
"Accounts and Reporting" class diagram (Sprint 4), which follows the Sprint 3 ERD.
ProgressReport is in reports/models.py.
"""
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models


class School(models.Model):
    """A school that users belong to. Students join with the school's join code."""

    # schoolId is Django's automatic id
    name = models.CharField(max_length=100)
    join_code = models.CharField(max_length=20, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    def check_join_code(self, code):
        """Return True if ``code`` matches this school's join code.

        Surrounding spaces are ignored, since codes are often typed or pasted
        with a stray space. A missing code (None) simply doesn't match.
        """
        if code is None:
            return False
        return code.strip() == self.join_code


class User(AbstractUser):
    """A BrightStart user. Set as AUTH_USER_MODEL in settings.

    Extends Django's built-in user (username, password, email, ...) with a
    role, a school and a grade level. Everyone shares this one model; the
    ``role`` field says what kind of user they are.
    """

    class Role(models.TextChoices):
        # (value stored in the database, label shown to people)
        STUDENT = "student", "Student"
        TUTOR = "tutor", "Tutor"
        PARENT = "parent", "Parent"
        ADMIN = "admin", "Admin"

    # PROTECT: a school can't be deleted while users still belong to it.
    school = models.ForeignKey(School, on_delete=models.PROTECT, null=True, blank=True,
                               related_name="users")
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.STUDENT)
    grade_level = models.PositiveSmallIntegerField(null=True, blank=True)  # students only
    created_at = models.DateTimeField(auto_now_add=True)

    def is_student(self):
        return self.role == self.Role.STUDENT

    def transfer_school(self, new_school):
        """Move this user to ``new_school`` and save the change."""
        self.school = new_school
        # Only write the changed column, so this can't overwrite other fields
        # that were changed elsewhere since this object was loaded.
        self.save(update_fields=["school"])


class ParentStudent(models.Model):
    """Links a parent account to a student (a parent can have several children,
    and a student can have several parents or guardians)."""

    parent = models.ForeignKey(User, on_delete=models.CASCADE, related_name="child_links")
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name="parent_links")
    relationship = models.CharField(max_length=20)  # e.g. "Mother", "Guardian"

    class Meta:
        unique_together = ["parent", "student"]  # composite key from the ERD

    def __str__(self):
        return f"{self.parent} -> {self.student} ({self.relationship})"

    def clean(self):
        """Reject links that make no sense. Run by the admin and by any
        ModelForm before saving (objects.create() does not call it)."""
        # Either side may be unset here if the form left it blank; that error
        # is reported separately, so only check what we have.
        if self.parent_id is None or self.student_id is None:
            return
        if self.parent_id == self.student_id:
            raise ValidationError("A user can't be linked as their own parent.")
        if self.parent.role != User.Role.PARENT:
            raise ValidationError({"parent": "This user doesn't have the Parent role."})
        if not self.student.is_student():
            raise ValidationError({"student": "This user doesn't have the Student role."})


class StudentInterest(models.Model):
    """Something a student likes (e.g. "Dinosaurs"), used to personalize
    examples and quests."""

    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name="interests")
    interest = models.CharField(max_length=50)

    class Meta:
        unique_together = ["student", "interest"]  # composite key from the ERD

    def __str__(self):
        return f"{self.student}: {self.interest}"
