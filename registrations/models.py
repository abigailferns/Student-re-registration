
from django.db import models
from django.conf import settings


# 1. Parent Model
class Parent(models.Model):
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    mobile = models.CharField(max_length=20)

    def __str__(self):
        return self.full_name


# 2. Student Model
class Student(models.Model):
    parent = models.ForeignKey(
        Parent,
        on_delete=models.CASCADE,
        related_name='students'
    )
    full_name = models.CharField(max_length=150)

    def __str__(self):
        return self.full_name


# 3. Registration Model
class Registration(models.Model):

    STATUS_CHOICES = [
        ('Submitted', 'Submitted'),
        ('Under Review', 'Under Review'),
        ('Pending Information', 'Pending Information'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    ]

    parent = models.ForeignKey(
        Parent,
        on_delete=models.PROTECT,
        related_name='registrations'
    )

    reference_number = models.CharField(
        max_length=30,
        unique=True
    )

    academic_year = models.CharField(max_length=20)

    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default='Submitted'
    )

    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['parent', 'academic_year'],
                name='unique_parent_academic_year'
            )
        ]

    def __str__(self):
        return self.reference_number


# 4. Registration Student Model
class RegistrationStudent(models.Model):

    CAMPUS_CHOICES = [
        ('Boys', 'Boys'),
        ('Girls', 'Girls'),
    ]

    RETURNING_CHOICES = [
        ('Returning', 'Returning'),
        ('Not Returning', 'Not Returning'),
        ('Undecided', 'Undecided'),
    ]

    registration = models.ForeignKey(
        Registration,
        on_delete=models.CASCADE,
        related_name='children'
    )

    student = models.ForeignKey(
        Student,
        on_delete=models.PROTECT,
        related_name='registrations'
    )

    current_grade = models.CharField(max_length=30)
    next_grade = models.CharField(max_length=30)

    campus = models.CharField(
        max_length=10,
        choices=CAMPUS_CHOICES
    )

    transport_needed = models.BooleanField()

    returning_decision = models.CharField(
        max_length=20,
        choices=RETURNING_CHOICES
    )

    reason = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['registration', 'student'],
                name='unique_student_per_registration'
            )
        ]

    def __str__(self):
        return self.student.full_name


# 5. Status History Model
class StatusHistory(models.Model):

    registration = models.ForeignKey(
        Registration,
        on_delete=models.CASCADE,
        related_name='status_history'
    )

    admin = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    old_status = models.CharField(
        max_length=30,
        blank=True
    )

    new_status = models.CharField(max_length=30)

    remark = models.TextField(blank=True)

    changed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.registration.reference_number}: {self.new_status}"
