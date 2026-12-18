"""
Accounts (owner: Judah Fralic).

Realizes User, School, ParentStudent and StudentInterest from the
"Accounts and Reporting" class diagram (Sprint 4), which follows the Sprint 3 ERD.
ProgressReport is in reports/models.py.
"""
from django.contrib.auth.models import AbstractUser
from django.db import models


class School(models.Model):
    # schoolId is Django's automatic id
    name = models.CharField(max_length=100)
    join_code = models.CharField(max_length=20, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    def check_join_code(self, code):
        return code.strip() == self.join_code


class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = "student", "Student"
        TUTOR = "tutor", "Tutor"
        PARENT = "parent", "Parent"
        ADMIN = "admin", "Admin"

    school = models.ForeignKey(School, on_delete=models.PROTECT, null=True, blank=True,
                               related_name="users")
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.STUDENT)
    grade_level = models.PositiveSmallIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_student(self):
        return self.role == self.Role.STUDENT

    def transfer_school(self, new_school):
        self.school = new_school
        self.save()


class ParentStudent(models.Model):
    parent = models.ForeignKey(User, on_delete=models.CASCADE, related_name="child_links")
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name="parent_links")
    relationship = models.CharField(max_length=20)

    class Meta:
        unique_together = ["parent", "student"]  # composite key from the ERD

    def __str__(self):
        return f"{self.parent} -> {self.student} ({self.relationship})"


class StudentInterest(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name="interests")
    interest = models.CharField(max_length=50)

    class Meta:
        unique_together = ["student", "interest"]  # composite key from the ERD

    def __str__(self):
        return f"{self.student}: {self.interest}"
