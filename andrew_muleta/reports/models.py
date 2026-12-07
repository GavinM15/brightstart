"""Prototype class realization: ProgressReport (owner: Andrew Muleta).

Realizes the ProgressReport class from Judah Fralic's "Accounts and Reporting" class
diagram (Sprint 4), which follows the Sprint 3 ERD. emailToParent() is stubbed until the
email server is set up.
"""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class ProgressReport(models.Model):
    # Attributes from the class diagram (reportId is Django's automatic id)
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                related_name="reports_received")   # studentId, 1 student
    tutor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
                              related_name="reports_written")      # tutorId, 1 tutor
    start_date = models.DateField()                                # startDate
    end_date = models.DateField()                                  # endDate
    comments = models.TextField(blank=True)                        # comments
    created_at = models.DateTimeField(auto_now_add=True)           # createdAt

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Report for {self.student} ({self.start_date} to {self.end_date})"

    @classmethod
    def generate(cls, tutor, student, start_date, end_date, comments=""):
        """+ generate(): save a report for one student over a date range (UC-04)."""
        if end_date < start_date:
            raise ValidationError("The end date must be on or after the start date.")
        return cls.objects.create(student=student, tutor=tutor, start_date=start_date,
                                  end_date=end_date, comments=comments)

    def email_to_parent(self):
        """+ emailToParent(): send the student's linked parents a secure link to this report.
        Stub: the email server is not set up yet."""
        raise NotImplementedError("Email delivery is planned for a later sprint.")
