"""Tests for the accounts app: the custom user model, schools and family links."""
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase

from .models import ParentStudent, School, StudentInterest, User


class AccountModelTests(TestCase):
    def setUp(self):
        self.school = School.objects.create(name="Bright Elementary", join_code="BRIGHT1")

    def test_custom_user_model_is_active(self):
        self.assertIs(get_user_model(), User)

    def test_new_users_default_to_student(self):
        user = User.objects.create_user(username="sam", password="pw-12345!")
        self.assertTrue(user.is_student())
        self.assertIsNone(user.school)

    def test_check_join_code_ignores_surrounding_spaces(self):
        self.assertTrue(self.school.check_join_code("  BRIGHT1 "))
        self.assertFalse(self.school.check_join_code("WRONG"))

    def test_check_join_code_handles_missing_code(self):
        # Regression: None used to crash with AttributeError.
        self.assertFalse(self.school.check_join_code(None))

    def test_transfer_school(self):
        user = User.objects.create_user(username="sam", school=self.school)
        other = School.objects.create(name="Sunrise Middle", join_code="SUN2")
        user.transfer_school(other)
        user.refresh_from_db()
        self.assertEqual(user.school, other)

    def test_parent_student_link_is_unique(self):
        parent = User.objects.create_user(username="pat", role=User.Role.PARENT)
        student = User.objects.create_user(username="sam")
        ParentStudent.objects.create(parent=parent, student=student, relationship="Mother")
        self.assertEqual(list(parent.child_links.values_list("student__username", flat=True)), ["sam"])
        with self.assertRaises(IntegrityError):
            ParentStudent.objects.create(parent=parent, student=student, relationship="Mother")

    def test_parent_student_link_validation(self):
        parent = User.objects.create_user(username="pat", role=User.Role.PARENT)
        student = User.objects.create_user(username="sam")
        ParentStudent(parent=parent, student=student, relationship="Father").full_clean()  # valid
        bad_links = [
            (parent, parent),    # linked to themselves
            (student, student),  # linked to themselves
            (student, parent),   # roles reversed
        ]
        for p, s in bad_links:
            with self.subTest(parent=p.username, student=s.username):
                with self.assertRaises(ValidationError):
                    ParentStudent(parent=p, student=s, relationship="x").full_clean()

    def test_student_interest_is_unique(self):
        student = User.objects.create_user(username="sam")
        StudentInterest.objects.create(student=student, interest="Dinosaurs")
        with self.assertRaises(IntegrityError):
            StudentInterest.objects.create(student=student, interest="Dinosaurs")
