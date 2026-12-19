"""Tests for ProgressReport."""
from datetime import date

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from .models import ProgressReport


class ProgressReportTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.tutor = User.objects.create_user(username="ms_lee", role=User.Role.TUTOR)
        self.student = User.objects.create_user(username="sam")

    def test_generate_saves_report(self):
        report = ProgressReport.generate(self.tutor, self.student, date(2026, 9, 1),
                                         date(2026, 9, 30), "Great progress on fractions.")
        self.assertEqual(report.student, self.student)
        self.assertEqual(list(self.tutor.reports_written.all()), [report])

    def test_generate_rejects_end_before_start(self):
        with self.assertRaises(ValidationError):
            ProgressReport.generate(self.tutor, self.student, date(2026, 9, 30), date(2026, 9, 1))
        self.assertFalse(ProgressReport.objects.exists())

    def test_model_validation_rejects_end_before_start(self):
        # Regression: only generate() used to check this, so the admin could
        # save a report that ended before it started.
        report = ProgressReport(student=self.student, tutor=self.tutor,
                                start_date=date(2026, 9, 30), end_date=date(2026, 9, 1))
        with self.assertRaises(ValidationError):
            report.full_clean()

    def test_email_to_parent_is_not_built_yet(self):
        report = ProgressReport.generate(self.tutor, self.student, date(2026, 9, 1), date(2026, 9, 30))
        with self.assertRaises(NotImplementedError):
            report.email_to_parent()
